"""Offline re-staging and independent raw-value/time audit; no model or new fetch."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.forecast_inputs import stage_single_run

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
SOURCE = BASE / "forecast_staging_sample_v1/20261208T152052Z_70775c9d"
PINNED = {
    "response.json": "4eefb1f5266229e4380925ad18f72655021c2508dc87cc3b58e136372afa21c4",
    "staged.json": "5d8c8ee12c603adc0256c531a24f84af3a9163b8bef797cd58128639c1beb68b",
}


def main():
    for name, expected in PINNED.items():
        if digest(SOURCE / name) != expected:
            raise ValueError("Source identity changed: " + name)
    source_receipt = json.loads((SOURCE / "readback.json").read_bytes())
    raw = json.loads((SOURCE / "response.json").read_bytes())
    old = json.loads((SOURCE / "staged.json").read_bytes())
    revised = stage_single_run(raw, initialization_utc="2024-07-01T00:00:00+00:00")
    if revised["forecast_rows"] != old["forecast_rows"] or revised["window"] != old["window"]:
        raise ValueError("Offline metadata correction changed scientific values")
    # Independent check reads provider arrays directly, not the preparator's FIELDS.
    fields = [k for k in raw["hourly"] if k != "time"]
    if len(fields) != 5 or len(raw["hourly"]["time"]) != 25:
        raise ValueError("Unexpected raw schema")
    origin = datetime(2024, 7, 1, tzinfo=UTC)
    value_checks = 0
    for i, row in enumerate(revised["forecast_rows"]):
        stamp = datetime.fromisoformat(raw["hourly"]["time"][i]).replace(tzinfo=UTC)
        assert stamp == origin + timedelta(hours=i)
        assert datetime.fromisoformat(row["valid_time_utc"]) == stamp
        assert datetime.fromisoformat(row["precipitation_interval_end_utc"]) == stamp
        assert datetime.fromisoformat(row["precipitation_interval_start_utc"]) == stamp - timedelta(
            hours=1
        )
        for field in fields:
            assert row[field] == raw["hourly"][field][i]
            value_checks += 1
    future_rain = raw["hourly"]["precipitation"][1:25]
    assert raw["hourly"]["precipitation"][0] is None
    assert len(future_rain) == 24 and all(v is not None for v in future_rain)
    assert sum(future_rain) == revised["window"]["forecast_rain_24h_mm"]
    assert revised["available_at_utc"] is None
    assert revised["availability_verified"] is False
    assert revised["operational_model_input_admitted"] is False
    out = (
        BASE
        / "forecast_staging_audit_v2"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    staged_path = out / "staged.json"
    staged_path.write_text(json.dumps(revised, indent=2) + "\n", encoding="utf-8")
    receipt = dict(
        status="pass_offline_raw_value_and_interval_audit_not_operational_admission",
        date="2026-12-08",
        source=str(SOURCE.relative_to(ROOT)).replace("\\", "/"),
        source_artifacts_sha256=PINNED,
        source_receipt_sha256=digest(SOURCE / "readback.json"),
        archived_producer_module_sha256=source_receipt["module_sha256"],
        current_module_sha256=digest(ROOT / "src/wildfire_risk_prediction/forecast_inputs.py"),
        metadata_revision="supplied_publication_timestamp_never_independently_verified_by_timestamp_alone",
        prior_staging_unchanged=True,
        raw_values_compared=value_checks,
        forecast_hours_compared=25,
        complete_future_rain_intervals=24,
        null_initial_boundary_preserved=True,
        source_and_revised_values_equal=True,
        availability_unknown=True,
        point_support_not_5km_area_mean=True,
        operational_admission=False,
        old_weather_feature_replacement=False,
        model_training_prediction_or_labels=False,
        network_requests=0,
        closed_test_values_loaded=False,
        staged_sha256=digest(staged_path),
        producer_sha256=digest(Path(__file__)),
    )
    (out / "readback.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
