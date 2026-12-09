"""Prepare independent past-weather and static context components, without target join."""

import hashlib
import io
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from wildfire_risk_prediction import landscape, weather_policy
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
COMPONENTS = BASE / "monthly_ndmi_components_v1/20261209T001622Z_2e716caf"
AUDIT = BASE / "monthly_ndmi_components_audit_v1/20261209T001819Z_ac7d6028/readback.json"
WEATHER = ROOT / "data/interim/meteorology"
STATIC = ROOT / "data/interim/landscape/v1"


def main():
    begun = time.monotonic()
    if digest(AUDIT) != "69747e02bea86c18f50913837d4b6f701765b76aba4c8d7713d8acc65afb10d8":
        raise ValueError("Prior independent component audit changed")
    previous = json.loads(AUDIT.read_text())
    if digest(COMPONENTS / "readback.json") != previous["source_receipt_sha256"]:
        raise ValueError("Component calendar source changed")
    component_receipt = json.loads((COMPONENTS / "readback.json").read_text())
    if digest(COMPONENTS / "partitions.json") != component_receipt["partitions_sha256"]:
        raise ValueError("Component calendar changed")
    dates = [
        row["issue_cutoff_utc"]
        for row in json.loads((COMPONENTS / "partitions.json").read_text())["partitions"]
    ]
    if len(dates) != 350 or len(set(dates)) != 350:
        raise ValueError("Unexpected issue calendar")
    if any(pd.Timestamp(stamp).year not in range(2018, 2024) for stamp in dates):
        raise ValueError("Validation/final sources closed before path access")
    scope_path = BASE / "water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
    if digest(scope_path) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Retained scope changed")
    scope = pd.read_csv(scope_path)
    kept = sorted(scope.loc[scope.water_scope_included, "grid_id"])
    policy_path = WEATHER / "model_v1/policy_manifest.json"
    if digest(policy_path) != "96ba5e517ac12df39b47c23fe50b43a3fddf3b6f8e68a71dcb60805d616a7c72":
        raise ValueError("Weather policy receipt changed")
    policy = json.loads(policy_path.read_text())
    if (
        policy["policy"] != weather_policy.specification()
        or digest(Path(weather_policy.__file__)) != policy["policy_code_sha256"]
        or digest(ROOT / "scripts/meteorology/prepare_era5_land.py")
        != policy["source_processing_code_sha256"]
    ):
        raise ValueError("Weather processing policy changed")
    audits, input_pins = {}, {str(policy_path.relative_to(ROOT)): digest(policy_path)}
    for item in policy["source_audits"]:
        path = ROOT / item["path"]
        if digest(path) != item["sha256"]:
            raise ValueError("Historical weather audit changed")
        audit = json.loads(path.read_text())
        if audit["status"] != "passed_with_open_gates" or audit["errors"]:
            raise ValueError("Weather source audit did not pass")
        for row in audit["checks"]["meteorology"]["days"]:
            if int(row["date"][:4]) not in range(2018, 2024):
                raise ValueError("Source-audit weather date outside permitted period")
            audits[row["date"]] = row
        input_pins[str(path.relative_to(ROOT))] = item["sha256"]
    static_manifest_path = STATIC / "manifest.json"
    if (
        digest(static_manifest_path)
        != "8fad7a76759baeebe0342dbe67343f7f02be4d86af64dece22956939c2c2e1bb"
    ):
        raise ValueError("Static source manifest changed")
    static_manifest = json.loads(static_manifest_path.read_text())
    static_path = STATIC / "grid_static.csv"
    raw_static = static_path.read_bytes()
    if hashlib.sha256(raw_static).hexdigest() != static_manifest["table_sha256"]:
        raise ValueError("Static source table changed")
    static = pd.read_csv(io.BytesIO(raw_static))
    landscape.validate_cover(static, static.grid_id.tolist())
    if not static.historical_available_at.isna().all():
        raise ValueError("Unknown static historical availability changed")
    physical = ["elevation_mean_m", "elevation_std_m", "slope_mean_deg"]
    if not np.isfinite(static[physical]).all().all():
        raise ValueError("Static elevation/slope values missing or infinite")
    for name in ("northness_mean", "eastness_mean"):
        if (
            not static[name].isna().eq(static.aspect_valid_area_m2.eq(0)).all()
            or not static[name].dropna().between(-1 - 1e-7, 1 + 1e-7).all()
        ):
            raise ValueError("Aspect missingness or direction bounds changed")
    context = static.set_index("grid_id").loc[kept].reset_index()
    context["eligible_for_training"] = False
    input_pins[str(static_manifest_path.relative_to(ROOT))] = digest(static_manifest_path)
    input_pins[str(static_path.relative_to(ROOT))] = static_manifest["table_sha256"]
    output = (
        BASE
        / "monthly_ndmi_environment_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    context.to_parquet(output / "static_context.parquet", index=False)
    writer, summary = None, []
    status, failure_class = "started", None
    try:
        for index, stamp in enumerate(dates, start=1):
            if time.monotonic() - begun > 300:
                raise TimeoutError("Local environment preparation exceeded 300s")
            issue = pd.Timestamp(stamp)
            day = issue.strftime("%Y-%m-%d")
            path = WEATHER / "daily" / (day + ".csv")
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != audits[day]["csv_sha256"]:
                raise ValueError("Original past-weather CSV changed")
            original = pd.read_csv(io.BytesIO(raw))
            result = weather_policy.transform(original).set_index("grid_id").loc[kept].reset_index()
            if not pd.to_datetime(result.prediction_timestamp_utc, utc=True).eq(issue).all():
                raise ValueError("Weather issue differs from planned issue")
            if (
                not pd.to_datetime(result.weather_source_window_start_utc, utc=True)
                .eq(issue - timedelta(days=1))
                .all()
                or not pd.to_datetime(result.weather_source_window_end_exclusive_utc, utc=True)
                .eq(issue)
                .all()
                or not pd.to_datetime(result.source_last_timestamp_utc, utc=True).lt(issue).all()
            ):
                raise ValueError("Weather source window reaches into the future")
            columns = (
                ["grid_id"]
                + weather_policy.MODEL_FEATURES
                + [
                    "source_last_timestamp_utc",
                    "weather_source_window_start_utc",
                    "weather_source_window_end_exclusive_utc",
                    "rain_interval_end_utc",
                    "rain_24h_interval_start_exclusive_utc",
                    "rain_72h_interval_start_exclusive_utc",
                    "rain_168h_interval_start_exclusive_utc",
                    "rain_336h_interval_start_exclusive_utc",
                    "weather_min_valid_area_fraction",
                    "weather_missing_any",
                    "weather_partial_area",
                    "weather_large_negative_rain",
                    "weather_primary_eligible",
                    "weather_sensitivity90_eligible",
                    "weather_observed_eligible",
                    "weather_policy_version",
                ]
            )
            frame = result[columns].copy()
            frame.insert(1, "issue_cutoff_utc", issue.isoformat())
            frame["historical_publication_time_known"] = False
            frame["eligible_for_training"] = False
            arrow = pa.Table.from_pandas(frame, preserve_index=False)
            if writer is None:
                writer = pq.ParquetWriter(
                    output / "past_weather.partial.parquet", arrow.schema, compression="zstd"
                )
            writer.write_table(arrow)
            input_pins[str(path.relative_to(ROOT))] = audits[day]["csv_sha256"]
            summary.append(
                {
                    "issue_cutoff_utc": stamp,
                    "rows": len(frame),
                    "missing_any_model_feature": int(
                        frame[weather_policy.MODEL_FEATURES].isna().any(axis=1).sum()
                    ),
                    **weather_policy.counts(result),
                }
            )
            if index % 100 == 0:
                print("Gecmis hava parcasi:", index, "/ 350 tarih", flush=True)
        status = "past_weather_and_static_candidates_prepared_without_target_join"
    except (Exception, KeyboardInterrupt) as error:
        status, failure_class = "stopped_without_environment_acceptance", type(error).__name__
        raise
    finally:
        if writer is not None:
            writer.close()
        if status.startswith("past_weather_and_static"):
            (output / "past_weather.partial.parquet").rename(output / "past_weather.parquet")
        write_json(output / "partitions.json", {"partitions": summary})
        write_json(output / "source_pins.json", input_pins)
        artifacts = {
            name: {"sha256": digest(output / name), "bytes": (output / name).stat().st_size}
            for name in [
                "past_weather.parquet",
                "static_context.parquet",
                "partitions.json",
                "source_pins.json",
            ]
            if (output / name).exists()
        }
        write_json(
            output / "readback.json",
            {
                "status": status,
                "failure_class": failure_class,
                "producer_sha256": digest(Path(__file__)),
                "weather_policy_code_sha256": digest(Path(weather_policy.__file__)),
                "prior_component_audit_sha256": digest(AUDIT),
                "artifacts": artifacts,
                "dates_completed": len(summary),
                "weather_rows": sum(row["rows"] for row in summary),
                "static_rows": len(context),
                "missing_any_model_feature_rows": sum(
                    row["missing_any_model_feature"] for row in summary
                ),
                "weather_primary_eligible_rows": sum(
                    row["weather_primary_eligible"] for row in summary
                ),
                "weather_sensitivity90_eligible_rows": sum(
                    row["weather_sensitivity90_eligible"] for row in summary
                ),
                "weather_feature_columns": weather_policy.MODEL_FEATURES,
                "static_candidate_feature_columns": static_manifest["model_candidate_features"],
                "historical_or_live_input_availability_proven": False,
                "future_weather_target_join_model_or_final_merge": False,
                "2024_or_2025_scientific_values_opened": False,
                "elapsed_seconds": time.monotonic() - begun,
            },
        )
        print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
        print(status, flush=True)


if __name__ == "__main__":
    main()
