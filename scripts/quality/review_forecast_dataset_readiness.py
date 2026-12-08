"""Read-only readiness review against the user's prospective location-risk product."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
DATA = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"
RECEIPT_SHA = "0e4cb3c9c767faf05599fd0ec20f9ea1eb06cc4809f9bcf409694704f0bf723b"


def main():
    assert digest(DATA / "readback.json") == RECEIPT_SHA
    report = json.loads((DATA / "readback.json").read_bytes())
    names = [
        "research_review.parquet",
        "assembly_review.json",
        "targets_review.json",
        "observation_review.json",
        "weather_review.json",
        "landscape_review.json",
        "vegetation_review.json",
    ]
    for name in names:
        assert digest(DATA / name) == report["artifact_sha256"][name]
    frame = pd.read_parquet(DATA / "research_review.parquet")
    assembly = json.loads((DATA / "assembly_review.json").read_bytes())
    target = json.loads((DATA / "targets_review.json").read_bytes())
    observation = json.loads((DATA / "observation_review.json").read_bytes())
    dates = pd.to_datetime(frame.prediction_timestamp_utc, utc=True)
    assert dates.dt.year.between(2018, 2022).all() and len(frame) == 44082
    counts = dict(
        rows=len(frame),
        cells=int(frame.grid_id.nunique()),
        rows_by_year={str(k): int(v) for k, v in dates.dt.year.value_counts().sort_index().items()},
        true_target_present_rows=int(frame.target.notna().sum()),
        accepted_L_present_rows=int(frame.accepted_L_membership.notna().sum()),
        observation_unknown_rows=int(frame.daily_observation_status.eq("unknown").sum()),
        negative_label_permission_rows=int(frame.negative_label_permitted.sum()),
        operational_eligible_rows=int(frame.operational_eligible.sum()),
        weather_availability_known_rows=int(frame.weather_available_at.notna().sum()),
        vegetation_30d_availability_known_rows=int(frame.vegetation_30d_available_at.notna().sum()),
        vegetation_60d_availability_known_rows=int(frame.vegetation_60d_available_at.notna().sum()),
        complete_27_features_rows=int(frame.missing_feature_count.eq(0).sum()),
        incomplete_features_rows=int(frame.missing_feature_count.gt(0).sum()),
    )
    assert counts["true_target_present_rows"] == target["true_target_present_rows"]
    assert counts["accepted_L_present_rows"] == target["accepted_L_present_rows"]
    assert counts["observation_unknown_rows"] == observation["unknown_rows"]
    assert counts["negative_label_permission_rows"] == 0
    checks = {
        "historical_research_table_integrity": "passed_for_existing_cohort_only",
        "accepted_new_fire_target_or_supported_PU_protocol": "open"
        if assembly["scientific_protocol_status"] != "accepted"
        else "requires_new_review",
        "representative_event_free_or_unlabelled_sampling": "not_demonstrated",
        "operational_input_availability": "not_ready"
        if counts["operational_eligible_rows"] == 0
        else "requires_operational_audit",
        "issued_weather_forecast_training_inputs": "not_in_current_27_feature_contract",
        "real_fire_independent_evaluation": "not_demonstrated_in_existing_reports",
        "winter_and_location_generalization": "not_demonstrated_by_existing_experiments",
        "multiple_future_daily_horizons": "not_accepted_current_target_is_next_24_hours",
        "exact_cabin_scale_probability": "unsupported_existing_unit_is_5km_cell",
        "final_labelled_merge": "blocked_no_approval_receipt",
    }
    out = (
        BASE
        / "forecast_dataset_readiness_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    result = dict(
        status="not_ready_for_prospective_wildfire_risk_product",
        date="2026-12-08",
        scope="existing_2018_2022_research_cohort_no_new_year_or_model",
        counts=counts,
        checks=checks,
        parts=assembly["parts"],
        scientific_protocol_status=assembly["scientific_protocol_status"],
        false_claim_avoided=(
            "Zero accepted targets does not rule out all PU research; "
            "the current protocol has not established true-fire risk estimation."
        ),
        source_sha256={name: digest(DATA / name) for name in names},
        producer_sha256=digest(Path(__file__)),
        new_training_prediction_label_or_final_merge=False,
        next_actions=[
            "Return to target and observation protocol before more raster or UI expansion",
            "Prepare weather issue, valid, availability and feature-compatibility contract",
            "Define independent chronological, geographic and seasonal assessment",
            "Present concrete scientific decision before changing target or split",
        ],
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
