"""Kullanıcı çalıştırır: sabit modeli yeniden eğitmeden 2023'te değerlendirir."""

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
from wildfire_risk_prediction.monthly_ndmi_assessment import assess_fixed_model
from wildfire_risk_prediction.monthly_ndmi_training import validate_role_frame
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="2023 değerlendirmesini kendin başlat")
    args = parser.parse_args()
    if not args.run:
        print("Bu adım 2023'te tahmin ve hata hesaplar. --run olmadan veri/model açılmaz.")
        return

    selection_path = ROOT / "configs/monthly_ndmi_frozen_selection_v1.json"
    selection = read_json(selection_path)
    release_path = ROOT / selection["release"]
    release = read_json(release_path)
    dataset = ROOT / release["dataset_path"]
    manifest_path = dataset / "manifest.json"
    if digest(manifest_path) != release["dataset_manifest_sha256"] or (
        release["dataset_manifest_sha256"] != selection["dataset_manifest_sha256"]
    ):
        raise ValueError("Kabul edilmiş veri seti değişmiş")
    for key in ("rule_plan", "selected_result", "other_result", "model"):
        if digest(ROOT / selection[key]) != selection[key + "_sha256"]:
            raise ValueError(f"Sabit seçim kaydı değişmiş: {key}")
    chosen = read_json(ROOT / selection["selected_result"])
    other = read_json(ROOT / selection["other_result"])
    if not chosen["metrics"]["mae"] < other["metrics"]["mae"]:
        raise ValueError("Önceden belirtilen 2022 seçim kuralı uyuşmuyor")
    if chosen["best_tree_count"] != selection["tree_count"] or (
        chosen["dataset_manifest_sha256"] != release["dataset_manifest_sha256"]
    ):
        raise ValueError("Sabit model kapsamı değişmiş")
    manifest = read_json(manifest_path)
    data_path = dataset / "separate_assessment.parquet"
    for path in (dataset / "columns.json", data_path):
        if digest(path) != manifest["artifacts"][path.name]["sha256"]:
            raise ValueError(f"Kabul edilmiş dosya değişmiş: {path.name}")
    columns = read_json(dataset / "columns.json")
    features, target = columns["features"], columns["target"]
    if features != chosen["features"] or target != chosen["target"]:
        raise ValueError("Sabit model girdi/hedef sırası uyuşmuyor")
    if selection["assessment_rows"] != release["primary_counts_by_role"]["separate_assessment"]:
        raise ValueError("Ayrı değerlendirme örneklemi değişmiş")

    sources = {
        "selection": selection_path,
        "release": release_path,
        "script": Path(__file__),
        "assessment_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_assessment.py",
        "metrics_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_training.py",
        "baseline_helper": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_baseline.py",
    }
    source_hashes = {name: digest(path) for name, path in sources.items()}
    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_assessment_2023_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "started.json",
        {
            "created_at_utc": datetime.now(UTC).isoformat(),
            "status": "started_not_completed",
            "source_hashes": source_hashes,
            "selection": selection,
        },
    )
    print("Seçim sabit: 600 ağaçlı kayıtlı model. Yeniden eğitim yapılmayacak.", flush=True)
    print("Yalnız 2023 ayrı değerlendirme dosyası açılıyor; 2025 kapalı.", flush=True)
    print("Sonuç klasörü:", output.relative_to(ROOT), flush=True)
    frame = pd.read_parquet(data_path)
    validate_role_frame(
        frame,
        features,
        target,
        selection["assessment_role"],
        [selection["assessment_year"]],
        selection["assessment_rows"],
    )
    model = xgb.XGBRegressor(n_jobs=4, device="cpu")
    model.load_model(ROOT / selection["model"])
    booster = model.get_booster()
    if booster.feature_names != features or booster.num_boosted_rounds() != selection["tree_count"]:
        raise ValueError("Yüklenen modelin girdi/ağaç bilgisi uyuşmuyor")
    started = perf_counter()
    predicted, metrics, by_month = assess_fixed_model(
        model, frame, features, target, selection["tree_count"]
    )
    elapsed = perf_counter() - started
    predictions = frame[["grid_id", "issue_cutoff_utc"]].copy()
    predictions["actual_future_ndmi"] = frame[target].to_numpy()
    predictions["xgboost_ndmi"] = predicted
    predictions["persistence_ndmi"] = frame.vegetation_30d_ndmi.to_numpy()
    predictions.to_parquet(output / "predictions.parquet", index=False)
    pd.DataFrame(by_month).to_csv(output / "by_month.csv", index=False)
    for key, path in sources.items():
        if digest(path) != source_hashes[key]:
            raise ValueError("Çalışma sırasında seçim/kod değişti")
    if digest(ROOT / selection["model"]) != selection["model_sha256"]:
        raise ValueError("Çalışma sırasında model değişti")
    write_json(
        output / "result.json",
        {
            "version": "monthly_ndmi_assessment_2023_v1",
            "status": "completed_fixed_2023_assessment",
            "created_at_utc": datetime.now(UTC).isoformat(),
            "intended_execution": "user_manual_assessment_step",
            "operator_identity_automatically_authenticated": False,
            "assessment_role": selection["assessment_role"],
            "year": 2023,
            "metrics": metrics,
            "by_month": by_month,
            "prediction_and_scoring_seconds": elapsed,
            "tree_count": selection["tree_count"],
            "model_sha256": selection["model_sha256"],
            "source_hashes": source_hashes,
            "dataset_manifest_sha256": digest(manifest_path),
            "input_sha256": digest(data_path),
            "artifact_sha256": {
                name: digest(output / name)
                for name in ("predictions.parquet", "by_month.csv", "started.json")
            },
            "model_fitting_performed": False,
            "model_selection_on_2023_performed": False,
            "baseline_scored_on_same_2023_rows": True,
            "2023_previously_used_for_technical_data_QA": True,
            "2025_values_opened": False,
            "actual_fire_performance_or_live_validation": False,
            "predictions_outside_index_bounds": int(np.sum(np.abs(predicted) > 1)),
            "prediction_clipping": False,
            "versions": {
                "python": platform.python_version(),
                "xgboost": xgb.__version__,
                "numpy": np.__version__,
                "pandas": pd.__version__,
            },
        },
    )
    print(f"\n2023 karşılaştırılan kayıt: {len(frame)}")
    print(f"XGBoost MAE:  {metrics['model']['mae']:.6f}")
    print(f"XGBoost RMSE: {metrics['model']['rmse']:.6f}")
    print(f"2023 basit referans MAE:  {metrics['baseline']['mae']:.6f}")
    print(f"2023 basit referans RMSE: {metrics['baseline']['rmse']:.6f}")
    reduction = metrics["error_reduction_percent"]["mae"]
    print(
        "2023 MAE hata azalması:",
        "tanımsız (referans hatası sıfır)" if reduction is None else f"%{reduction:.2f}",
    )
    print("Ay bazında sonuçlar by_month.csv içinde. Model yeniden eğitilmedi.")
    print("Birim NDMI; gerçek yangın olasılığı veya canlı ürün doğrulaması değildir.")
    print("Sonuç klasörü:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
