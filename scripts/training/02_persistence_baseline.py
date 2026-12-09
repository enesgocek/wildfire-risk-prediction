"""Kullanıcı çalıştırır: 2022'de son NDMI özetiyle basit hata karşılaştırması."""

import argparse
import json
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_baseline import persistence_reference
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="2022 karşılaştırmasını elle başlat")
    args = parser.parse_args()
    if not args.run:
        print("Bu adım 2022 kayıtlarında hata hesaplar. Elle başlatmak için --run kullan.")
        return

    release_path = ROOT / "configs/monthly_ndmi_release_v1.json"
    release = json.loads(release_path.read_text(encoding="utf-8"))
    dataset = ROOT / release["dataset_path"]
    manifest_path = dataset / "manifest.json"
    if digest(manifest_path) != release["dataset_manifest_sha256"]:
        raise ValueError("Kabul edilmiş veri seti manifesti değişmiş")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    path = dataset / "tuning.parquet"
    if digest(path) != manifest["artifacts"][path.name]["sha256"]:
        raise ValueError("Kabul edilmiş 2022 dosyası değişmiş")
    target = release["target"]
    frame = pd.read_parquet(
        path,
        columns=["grid_id", "issue_cutoff_utc", "role", "main_0p8", "vegetation_30d_ndmi", target],
    )
    times = pd.to_datetime(frame.issue_cutoff_utc, utc=True)
    if (
        len(frame) != release["primary_counts_by_role"]["tuning"]
        or not frame.role.eq("tuning").all()
        or not frame.main_0p8.all()
        or not times.dt.year.eq(2022).all()
        or frame.duplicated(["grid_id", "issue_cutoff_utc"]).any()
    ):
        raise ValueError("Seçili 2022 karşılaştırma kapsamı değişmiş")

    print("Basit referans: gelecekteki NDMI = geçmiş 30 günlük NDMI özeti.")
    predicted, metrics = persistence_reference(frame.vegetation_30d_ndmi, frame[target])
    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_persistence_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    predictions = frame[["grid_id", "issue_cutoff_utc"]].copy()
    predictions["actual_future_ndmi"] = frame[target].to_numpy()
    predictions["persistence_ndmi"] = predicted
    predictions["absolute_error"] = np.abs(predicted - frame[target].to_numpy())
    predictions.to_parquet(output / "predictions.parquet", index=False)
    result = {
        "version": "monthly_ndmi_persistence_baseline_v1",
        "status": "completed_tuning_reference_scoring",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "intended_execution": "user_manual_training_step",
        "operator_identity_automatically_authenticated": False,
        "method": "future_30day_NDMI_equals_past_30day_NDMI",
        "evaluation_role": "tuning_2022",
        "metrics": metrics,
        "dataset_manifest_sha256": digest(manifest_path),
        "input_sha256": digest(path),
        "release_config_sha256": digest(release_path),
        "script_sha256": digest(Path(__file__)),
        "metric_helper_sha256": digest(
            ROOT / "src/wildfire_risk_prediction/monthly_ndmi_baseline.py"
        ),
        "predictions_sha256": digest(output / "predictions.parquet"),
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "pandas_version": pd.__version__,
        "model_fitting_performed": False,
        "scoring_performed": True,
        "2023_or_2025_values_opened": False,
        "actual_fire_performance_or_percentage": False,
    }
    write_json(output / "result.json", result)
    print(f"Karşılaştırılan kayıt: {metrics['rows']}")
    print(f"MAE:  {metrics['mae']:.6f}")
    print(f"RMSE: {metrics['rmse']:.6f}")
    print("Birim: NDMI indeks birimi; yüzde yangın riski değildir.")
    print("Bir model öğrenilmedi; yalnız basit referansın hatası hesaplandı.")
    print("2023 ayrı değerlendirme ve 2025 final dosyaları açılmadı.")
    print("Sonuç klasörü:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
