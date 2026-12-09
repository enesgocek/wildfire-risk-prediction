"""Describe the last ready reference honestly; never execute an unadmitted current model."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_inference import (
    FEATURES,
    LANDSCAPE,
    VEGETATION,
    WEATHER,
    feature_units,
    prepare_features,
    utc,
)

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / (
    "outputs/reports/dataset/current_input_bundle_audit_v1/20261209T161359Z_35820b37/readback.json"
)
AUDIT_SHA = "8e0f594419837abb34d72d50eea1eb880e036fa49d9905980890e771ae03d8a3"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No data opened. Use --run to build a dated availability record, no prediction.")
        return
    assert digest(AUDIT) == AUDIT_SHA, "candidate audit identity changed"
    audit = load(AUDIT)
    for name, expected in audit["source_reports"].items():
        assert digest(ROOT / name) == expected, "upstream report identity changed"
    assert (
        digest(ROOT / "scripts/quality/audit_current_input_bundle.py") == audit["producer_sha256"]
    )
    candidate = AUDIT.parent / "candidate_inputs_not_admitted.parquet"
    assert digest(candidate) == audit["candidate_sha256"]
    frame = pd.read_parquet(candidate)
    assert frame.shape == (1, 28) and frame.columns.tolist() == FEATURES
    reports = {
        Path(name).parent.parent.name: ROOT / name
        for name in audit["source_reports"]
        if Path(name).name == "readback.json"
    }
    weather_path = reports["era5_land_source_audit_v1"]
    satellite_path = reports["current_landsat_support_v1"]
    weather = load(weather_path)["samples"]["recent"]["summary"]
    satellite = load(satellite_path)
    issued = datetime.now(UTC).isoformat()
    sources = {}
    for group, names, evidence, method in (
        ("weather", WEATHER, weather_path, "era5_land_ARCO_single_native_point336_v1"),
        ("vegetation", VEGETATION, satellite_path, "landsat_local_NN_E6933_30m_v1"),
        ("landscape", LANDSCAPE, AUDIT, "landscape_retro_v1"),
    ):
        sources[group] = {
            "method": method,
            "spatial_support": "native_pixels_AOI_area_weighted",
            "values": {name: float(frame.iloc[0][name]) for name in names},
            "units": {name: feature_units(name) for name in names},
            "observed_available_by_utc": issued,
            "availability_evidence_sha256": digest(evidence),
        }
    sources["weather"].update(
        {
            key: weather[key]
            for key in (
                "window_start_utc",
                "window_end_exclusive_utc",
                "last_sample_utc",
                "rain_interval_end_utc",
            )
        }
    )
    sources["weather"]["full_valid_area"] = True
    for hours in (24, 72, 168, 336):
        sources["weather"][f"rain_{hours}h_start_exclusive_utc"] = weather["rain_quality"][
            str(hours)
        ]["interval_start_exclusive_utc"]
    cutoff = utc(audit["reference_cutoff_utc"])
    sources["vegetation"]["windows"] = {
        str(row["window_days"]): {
            "start_utc": (cutoff - timedelta(days=row["window_days"])).isoformat(),
            "end_exclusive_utc": cutoff.isoformat(),
            "latest_batch_acquisition_utc": row["latest_batch_acquisition_utc"],
            "support_to_aoi_ratio": row["support_to_AOI_ratio"],
        }
        for row in satellite["summaries"]
    }
    sources["landscape"]["reference_year"] = 2017
    payload = {
        "grid_id": audit["grid_id"],
        "reference_cutoff_utc": cutoff.isoformat(),
        "issued_at_utc": issued,
        "target_endpoint_utc": audit["target_endpoint_utc"],
        "mode": "prospective_candidate",
        "sources": sources,
    }
    prepared = prepare_features(payload, {audit["grid_id"]})
    assert prepared.pop("frame") is None and not prepared["ready"]
    assert sorted(prepared["errors"]) == [
        "vegetation_preprocessing_method_not_matched",
        "weather_preprocessing_method_not_matched",
    ], prepared["errors"]
    assert prepared["target_window_has_started_at_issue"]
    result = {
        "status": "current_candidate_available_source_contract_rejects_prediction",
        "user_time_presentation_decision": "2026-12-09_A_last_ready_reference_explicit_period",
        "time_contract": prepared,
        "candidate_features_complete": True,
        "latest_satellite_acquisition_utc": max(
            row["latest_batch_acquisition_utc"] for row in satellite["summaries"]
        ),
        "weather_observations_are_forecast": False,
        "daily_fire_weather_is_separate": True,
        "model_executed": False,
        "prediction_ndmi": None,
        "is_fire_occurrence_probability": False,
        "production_admission": False,
        "input_hashes": {
            AUDIT.relative_to(ROOT).as_posix(): digest(AUDIT),
            candidate.relative_to(ROOT).as_posix(): digest(candidate),
            "src/wildfire_risk_prediction/monthly_ndmi_inference.py": digest(
                ROOT / "src/wildfire_risk_prediction/monthly_ndmi_inference.py"
            ),
        },
        "producer_sha256": digest(Path(__file__)),
    }
    output = (
        ROOT
        / "outputs/reports/dataset/monthly_recent_context_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    (output / "payload_not_admitted.json").write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    result["payload_sha256"] = digest(output / "payload_not_admitted.json")
    (output / "readback.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(output.relative_to(ROOT))
    print("Current model blocked by two explicit source-method mismatches; period retained.")


if __name__ == "__main__":
    main()
