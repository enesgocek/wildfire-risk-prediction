"""Connect the inspected cohort schema to frozen models without fit or prediction."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
ASSEMBLY = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"
AUDIT = BASE / "research_assembly_audit_v1/20261207T172107Z_2925af0f/readback.json"
MODELS = BASE / "primary_weather_rank_run_v1/20261123T143258Z_35678270"


def main():
    pins = {
        ASSEMBLY
        / "readback.json": "0e4cb3c9c767faf05599fd0ec20f9ea1eb06cc4809f9bcf409694704f0bf723b",
        AUDIT: "8a61125b66495325ae375fc4b47aa17db2a51863945969a7e125bc9a8481341e",
        MODELS
        / "readback.json": "004f7d27d6b0f1825b2b00d7a2825b311e2483b5f2d73c7063cadd9b45b2946d",
    }
    if not all(digest(p) == h for p, h in pins.items()):
        raise ValueError("Pinned source identity changed")
    result = json.loads((ASSEMBLY / "readback.json").read_bytes())
    parquet = ASSEMBLY / "research_review.parquet"
    if digest(parquet) != result["artifact_sha256"][parquet.name]:
        raise ValueError("Working dataset changed")
    pins[parquet] = digest(parquet)
    models = json.loads((MODELS / "readback.json").read_bytes())
    fields = models["features"]
    if not isinstance(fields, list) or len(fields) != 15:
        raise ValueError("Expected frozen 15-field model schema")
    rankers = {}
    for name, sha in models["artifact_sha256"].items():
        if name.endswith("/ranker.json"):
            path = MODELS / name
            if digest(path) != sha:
                raise ValueError("Frozen model changed")
            if json.loads(path.read_bytes())["learner"]["feature_names"] != fields:
                raise ValueError("Frozen model feature order changed")
            pins[path] = sha
            rankers[name] = sha
    if len(rankers) != 9:
        raise ValueError("Expected nine existing models")
    data = pd.read_parquet(parquet)
    finite = np.isfinite(data[fields].to_numpy(dtype=float)).all(axis=1)
    weather = data.weather_primary_eligible.eq(True).to_numpy()
    eligible = finite & weather
    years = pd.to_datetime(data.prediction_timestamp_utc, utc=True).dt.year
    by_year = {
        str(y): {
            "rows": int((years == y).sum()),
            "finite_15_fields": int((finite & (years == y)).sum()),
            "primary_weather_and_finite_15": int((eligible & (years == y)).sum()),
        }
        for y in sorted(years.unique())
    }
    out = (
        BASE
        / "research_model_handoff_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    report = {
        "status": "existing_dataset_model_schema_handoff_ready_no_fit_or_prediction",
        "analysis_date": "2026-12-07",
        "feature_columns_in_model_order": fields,
        "feature_columns_exclude_proposals_QA_and_targets": True,
        "rows": len(data),
        "finite_15_fields_rows": int(finite.sum()),
        "primary_weather_and_finite_15_rows": int(eligible.sum()),
        "by_year": by_year,
        "frozen_models_verified": len(rankers),
        "models_fit_period_changed": False,
        "new_training_or_prediction": False,
        "dataset_is_true_labelled_fire_risk_training_data": False,
        "row_support_is_scientific_acceptance_or_training_permission": False,
        "input_sha256": {p.relative_to(ROOT).as_posix(): h for p, h in pins.items()},
        "producer_sha256": digest(Path(__file__)),
    }
    (out / "readback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix(), flush=True)
    print(
        json.dumps(
            {
                k: v
                for k, v in report.items()
                if k not in ("input_sha256", "feature_columns_in_model_order")
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
