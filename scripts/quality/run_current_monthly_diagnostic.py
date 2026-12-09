"""One explicitly authorized Muğla diagnostic; not the production inference path."""

import argparse
import json
import math
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
from xgboost import XGBRegressor

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "configs/monthly_ndmi_current_diagnostic_v1.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No model or data opened. --run permits exactly the one-cell diagnostic plan.")
        return
    start = time.monotonic()
    plan = load(PLAN)
    assert plan["user_decision"] == "2026-12-09_A_single_Mugla_unadmitted_method_diagnostic"
    assert plan["max_prediction_calls"] == 1 and plan["max_rows"] == 1
    assert plan["new_training"] is False and plan["production_admission"] is False
    for name, sha in plan["input_hashes"].items():
        assert digest(ROOT / name) == sha, "planned input identity changed"
    context = load(ROOT / plan["context_report"])
    audit = load(ROOT / plan["candidate_audit"])
    assert audit["grid_id"] == "E6933_5K_V1_C546_R883" == plan["only_grid_id"]
    assert audit["reference_cutoff_utc"] == "2026-11-29T00:00:00+00:00"
    assert audit["target_endpoint_utc"] == "2026-12-29T00:00:00+00:00"
    assert pd.Timestamp.now(tz="UTC") < pd.Timestamp(audit["target_endpoint_utc"])
    assert sorted(context["time_contract"]["errors"]) == [
        "vegetation_preprocessing_method_not_matched",
        "weather_preprocessing_method_not_matched",
    ]
    assert context["production_admission"] is False
    for name, sha in audit["source_reports"].items():
        assert digest(ROOT / name) == sha, "source identity changed"
    candidate = ROOT / plan["candidate_path"]
    assert digest(candidate) == audit["candidate_sha256"]
    X = pd.read_parquet(candidate)
    assert X.shape == (1, 28) and X.columns.tolist() == FEATURES
    assert X.notna().all().all() and all(math.isfinite(v) for v in X.iloc[0])
    selection = load(ROOT / plan["model_selection"])
    assert selection["features"] == FEATURES
    assert digest(ROOT / selection["model"]) == selection["model_sha256"]
    model = XGBRegressor(n_jobs=4)
    model.load_model(ROOT / selection["model"])
    prediction = DecodedPredictor(model, selection["output_mode"]).predict(
        X, iteration_range=(0, selection["tree_count"])
    )
    value = float(prediction[0])
    assert math.isfinite(value)
    for name, sha in plan["input_hashes"].items():
        assert digest(ROOT / name) == sha, "input identity changed during diagnostic"
    output = ROOT / "outputs/reports/experiments/monthly_ndmi_current_diagnostic_v1" / (
        datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    )
    output.mkdir(parents=True, exist_ok=False)
    past = float(X.iloc[0]["vegetation_30d_ndmi"])
    result = {
        "status": "one_authorized_current_diagnostic_not_source_or_product_admission",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "grid_id": audit["grid_id"],
        "reference_cutoff_utc": audit["reference_cutoff_utc"],
        "target_window_start_utc": audit["target_window_start_utc"],
        "target_endpoint_utc": audit["target_endpoint_utc"],
        "reference_age_days_at_diagnostic": (
            pd.Timestamp.now(tz="UTC") - pd.Timestamp(audit["reference_cutoff_utc"])
        ).total_seconds() / 86400,
        "latest_satellite_acquisition_utc": context["latest_satellite_acquisition_utc"],
        "past_30d_ndmi": past,
        "experimental_predicted_future_30d_ndmi": value,
        "predicted_change_from_past_30d_ndmi": value - past,
        "prediction_outside_index_bounds": abs(value) > 1,
        "prediction_clipped": False,
        "source_method_mismatches_preserved": context["time_contract"]["errors"],
        "production_gate_ready": context["time_contract"]["ready"],
        "separate_diagnostic_authorization": plan["user_decision"],
        "prediction_calls": 1,
        "row_count": 1,
        "tree_count": selection["tree_count"],
        "elapsed_seconds": time.monotonic() - start,
        "source_equivalence_accepted": False,
        "accuracy_measured_on_this_current_period": False,
        "all_location_admission": False,
        "production_admission": False,
        "fire_occurrence_probability": False,
        "new_training": False,
        "final_2025_values_opened": False,
        "paid_cloud_used": False,
        "input_hashes": plan["input_hashes"],
        "plan_sha256": digest(PLAN),
        "producer_sha256": digest(Path(__file__)),
    }
    (output / "readback.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(output.relative_to(ROOT))
    print(f"Experimental future-period NDMI: {value:.8f}; past NDMI: {past:.8f}")
    print("One cell; source mismatch retained; no production admission or new training.")


if __name__ == "__main__":
    main()
