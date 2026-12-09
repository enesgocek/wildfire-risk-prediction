"""Kullanıcı çalıştırır: aynı XGBoost ayarları, yalnız 600 ağaç üst sınırı."""

import argparse
import json
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import numpy as np
import pandas as pd
import xgboost as xgb

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_training import regression_errors, validate_role_frame
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run", action="store_true", help="600 ağaç sınırıyla karşılaştırmayı kendin başlat"
    )
    args = parser.parse_args()
    if not args.run:
        print("Bu komut model eğitir. Elle başlatmak için --run kullan; henüz veri açılmadı.")
        return

    plan_path = ROOT / "configs/monthly_ndmi_xgboost_600_v1.json"
    plan = read_json(plan_path)
    previous_path = ROOT / plan["previous_result"]
    if digest(previous_path) != plan["previous_result_sha256"]:
        raise ValueError("İlk deneme sonucu değişmiş")
    previous = read_json(previous_path)
    if previous["best_tree_count"] != 300 or previous["params"]["n_estimators"] != 300:
        raise ValueError("İlk deneme ağaç sınırına ulaşmış olmalı")
    expected_params = dict(previous["params"], n_estimators=600)
    if plan["params"] != expected_params:
        raise ValueError("Bu karşılaştırmada yalnız ağaç üst sınırı değişebilir")
    release_path = ROOT / plan["release"]
    release = read_json(release_path)
    dataset = ROOT / release["dataset_path"]
    manifest_path = dataset / "manifest.json"
    if digest(manifest_path) != release["dataset_manifest_sha256"]:
        raise ValueError("Kabul edilmiş manifest değişmiş")
    manifest = read_json(manifest_path)
    for name in ("columns.json", "learning.parquet", "tuning.parquet"):
        if digest(dataset / name) != manifest["artifacts"][name]["sha256"]:
            raise ValueError(f"Kabul edilmiş dosya değişmiş: {name}")
    columns = read_json(dataset / "columns.json")
    features, target = columns["features"], columns["target"]
    if target != release["target"] or len(features) != release["primary_feature_count"]:
        raise ValueError("Girdi/hedef sözleşmesi değişmiş")
    if (
        previous["dataset_manifest_sha256"] != release["dataset_manifest_sha256"]
        or previous["features"] != features
        or previous["target"] != target
    ):
        raise ValueError("İlk denemeyle veri/girdi/hedef uyuşmuyor")

    baseline_path = ROOT / plan["baseline_result"]
    if digest(baseline_path) != plan["baseline_result_sha256"]:
        raise ValueError("Karşılaştırma referansı değişmiş")
    baseline = read_json(baseline_path)
    if (
        baseline["dataset_manifest_sha256"] != release["dataset_manifest_sha256"]
        or baseline["input_sha256"] != manifest["artifacts"]["tuning.parquet"]["sha256"]
        or baseline["evaluation_role"] != "tuning_2022"
    ):
        raise ValueError("Referansın veri kapsamı uyuşmuyor")
    baseline_predictions = baseline_path.parent / "predictions.parquet"
    if digest(baseline_predictions) != baseline["predictions_sha256"]:
        raise ValueError("Referans tahmin kaydı değişmiş")

    print("Veri kimlikleri doğrulandı. Yalnız 2018–2021 öğrenme ve 2022 ayar açılıyor.", flush=True)
    frames = {}
    for role in ("learning", "tuning"):
        frame = pd.read_parquet(dataset / f"{role}.parquet")
        validate_role_frame(
            frame,
            features,
            target,
            role,
            plan[f"{role}_years"],
            release["primary_counts_by_role"][role],
        )
        frames[role] = frame
    learning, tuning = frames["learning"], frames["tuning"]
    reference = pd.read_parquet(baseline_predictions)
    pd.testing.assert_frame_equal(
        reference[["grid_id", "issue_cutoff_utc"]],
        tuning[["grid_id", "issue_cutoff_utc"]],
    )
    np.testing.assert_array_equal(
        reference.actual_future_ndmi.to_numpy(), tuning[target].to_numpy()
    )
    np.testing.assert_array_equal(
        reference.persistence_ndmi.to_numpy(), tuning.vegetation_30d_ndmi.to_numpy()
    )

    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_xgboost_600_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    helper_path = ROOT / "src/wildfire_risk_prediction/monthly_ndmi_training.py"
    source_hashes = {
        "plan": digest(plan_path),
        "release": digest(release_path),
        "script": digest(Path(__file__)),
        "helper": digest(helper_path),
    }
    write_json(
        output / "started.json",
        {
            "created_at_utc": datetime.now(UTC).isoformat(),
            "status": "started_not_completed",
            "plan": plan,
            "source_hashes": source_hashes,
        },
    )
    print(f"Öğrenme: {len(learning)} kayıt × {len(features)} girdi", flush=True)
    print(f"Ayar: {len(tuning)} kayıt; en fazla 600 ağaç, CPU üzerinde 4 iş parçacığı.", flush=True)
    print("2022 hatası 30 tur iyileşmezse durur. Her 25 turda hata yazılır.", flush=True)
    print("Sonuç klasörü:", output.relative_to(ROOT), flush=True)

    # X geçmiş girdiler, y gelecek gözlenen NDMI özetidir. Tarihler rastgele karıştırılmaz.
    model = xgb.XGBRegressor(**plan["params"])
    started = perf_counter()
    model.fit(
        learning[features],
        learning[target],
        eval_set=[(tuning[features], tuning[target])],
        verbose=25,
    )
    # Erken durdurmanın seçtiği en iyi ağaç sayısı; 2023 bu seçime katılmaz.
    predicted = model.predict(tuning[features], iteration_range=(0, model.best_iteration + 1))
    elapsed = perf_counter() - started
    metrics = regression_errors(tuning[target], predicted)
    selected_current = metrics["mae"] < previous["metrics"]["mae"]
    improvement = {
        metric: 100 * (1 - metrics[metric] / baseline["metrics"][metric])
        for metric in ("mae", "rmse")
    }
    model.save_model(output / "model.ubj")
    predictions = tuning[["grid_id", "issue_cutoff_utc"]].copy()
    predictions["actual_future_ndmi"] = tuning[target].to_numpy()
    predictions["xgboost_ndmi"] = predicted
    predictions["persistence_ndmi"] = reference.persistence_ndmi.to_numpy()
    predictions.to_parquet(output / "predictions.parquet", index=False)
    write_json(output / "learning_curve.json", model.evals_result())
    # Çalışma sırasında kod/plan değişirse tamamlanmış sonuç diye kabul etme.
    for key, path in {
        "plan": plan_path,
        "release": release_path,
        "script": Path(__file__),
        "helper": helper_path,
    }.items():
        if digest(path) != source_hashes[key]:
            raise ValueError("Çalışma sırasında kod veya plan değişti")
    result = {
        "version": "monthly_ndmi_xgboost_600_v1",
        "status": "completed_tuning_not_final_assessment",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "intended_execution": "user_manual_training_step",
        "operator_identity_automatically_authenticated": False,
        "learning_rows": len(learning),
        "tuning_rows": len(tuning),
        "features": features,
        "target": target,
        "params": plan["params"],
        "metrics": metrics,
        "baseline_metrics": baseline["metrics"],
        "error_reduction_percent": improvement,
        "comparison_scope": "same_2022_tuning_rows_not_final_or_fire_accuracy",
        "best_iteration_zero_based": model.best_iteration,
        "best_tree_count": model.best_iteration + 1,
        "trained_boosting_rounds": model.get_booster().num_boosted_rounds(),
        "fit_and_predict_seconds": elapsed,
        "raw_prediction_min": float(np.min(predicted)),
        "raw_prediction_max": float(np.max(predicted)),
        "predictions_outside_index_bounds": int(np.sum(np.abs(predicted) > 1)),
        "prediction_clipping": False,
        "dataset_manifest_sha256": digest(manifest_path),
        "learning_sha256": manifest["artifacts"]["learning.parquet"]["sha256"],
        "tuning_sha256": manifest["artifacts"]["tuning.parquet"]["sha256"],
        "baseline_result_sha256": digest(baseline_path),
        "previous_result_path": plan["previous_result"],
        "previous_result_sha256": digest(previous_path),
        "previous_metrics": previous["metrics"],
        "previous_model_artifact_hashes": previous["artifact_sha256"],
        "selection_rule": plan["post_trial_rule"],
        "recommended_selection": "current_600_cap" if selected_current else "previous_300_cap",
        "source_hashes": source_hashes,
        "artifact_sha256": {
            name: digest(output / name)
            for name in ("model.ubj", "predictions.parquet", "learning_curve.json", "started.json")
        },
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "xgboost": xgb.__version__,
        },
        "2023_or_2025_values_opened": False,
        "actual_fire_performance_or_live_validation": False,
    }
    write_json(output / "result.json", result)
    print(f"\nXGBoost MAE:  {metrics['mae']:.6f}")
    print(f"XGBoost RMSE: {metrics['rmse']:.6f}")
    print(f"Basit referans MAE:  {baseline['metrics']['mae']:.6f}")
    print(f"Basit referans RMSE: {baseline['metrics']['rmse']:.6f}")
    print(f"MAE hata azalması: %{improvement['mae']:.2f} (eksi değer: daha kötü)")
    print(f"Seçilen ağaç sayısı: {model.best_iteration + 1}")
    print(f"Eğitim ve tahmin süresi: {elapsed:.1f} saniye")
    print(f"Önceki 300 ağaç sınırının MAE'si: {previous['metrics']['mae']:.6f}")
    selection = "bu deneme" if selected_current else "önceki 300 ağaçlı deneme"
    print(f"2022 MAE'sine göre önerilen seçim: {selection}")
    print("Sonraki adım seçimi sabitleyip ayrı 2023 değerlendirmesini hazırlamak.")
    print("2022 ayar sonucudur; 2023/2025 açılmadı. Birim NDMI; yangın yüzdesi değil.")
    print("Sonuç klasörü:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
