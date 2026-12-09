"""Independently check all weather numbers and summarize prospective split support."""

import hashlib
import io
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
ENVIRONMENT = BASE / "monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294"
VEGETATION = BASE / "monthly_ndmi_components_v1/20261209T001622Z_2e716caf"


def main():
    begun = time.monotonic()
    if digest(ENVIRONMENT / "readback.json") != (
        "44d267e4379fc96856607d987bcddeb9f9bfa16ae59486ed1f6bbb3fa5e1cd77"
    ):
        raise ValueError("Environment receipt changed")
    env = json.loads((ENVIRONMENT / "readback.json").read_text())
    if env["status"] != "past_weather_and_static_candidates_prepared_without_target_join":
        raise ValueError("Environment preparation is incomplete")
    if (
        digest(ROOT / "scripts/quality/prepare_monthly_ndmi_environment.py")
        != env["producer_sha256"]
    ):
        raise ValueError("Environment preparation code changed")
    for name, item in env["artifacts"].items():
        if name not in {
            "past_weather.parquet",
            "static_context.parquet",
            "partitions.json",
            "source_pins.json",
        }:
            raise ValueError("Unexpected environment artifact")
        if digest(ENVIRONMENT / name) != item["sha256"]:
            raise ValueError("Environment artifact changed")
    if digest(VEGETATION / "readback.json") != (
        "48d23d4b1c3759c852ba2f3122260a51acce4cf5836306493c7937f45eea80d8"
    ):
        raise ValueError("Vegetation receipt changed")
    veg = json.loads((VEGETATION / "readback.json").read_text())
    for name in ("inputs.parquet", "targets.parquet"):
        if digest(VEGETATION / name) != veg["artifacts"][name]["sha256"]:
            raise ValueError("Vegetation candidate component changed")
    pins = json.loads((ENVIRONMENT / "source_pins.json").read_text())
    scope_path = BASE / "water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
    if digest(scope_path) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Cell scope changed")
    scope = pd.read_csv(scope_path)
    ids = sorted(scope.loc[scope.water_scope_included, "grid_id"])
    static_path = ROOT / "data/interim/landscape/v1/grid_static.csv"
    if digest(static_path) != pins[str(static_path.relative_to(ROOT))]:
        raise ValueError("Static source changed")
    original_static = pd.read_csv(static_path).set_index("grid_id").loc[ids].reset_index()
    context = pd.read_parquet(ENVIRONMENT / "static_context.parquet")
    pd.testing.assert_frame_equal(
        context[original_static.columns], original_static, check_dtype=False, rtol=1e-12, atol=1e-12
    )
    if context.eligible_for_training.any():
        raise ValueError("Unapproved static training admission")
    wp = pq.ParquetFile(ENVIRONMENT / "past_weather.parquet")
    xp = pq.ParquetFile(VEGETATION / "inputs.parquet")
    yp = pq.ParquetFile(VEGETATION / "targets.parquet")
    if any(p.num_row_groups != 350 for p in (wp, xp, yp)):
        raise ValueError("Component date counts differ")
    profiles = []
    full_rows, numerical_values = 0, 0
    for index in range(350):
        if time.monotonic() - begun > 180:
            raise TimeoutError("Environment audit exceeded 180s")
        w, x, y = [p.read_row_group(index).to_pandas() for p in (wp, xp, yp)]
        issue = pd.Timestamp(w.issue_cutoff_utc.iloc[0])
        if issue.year not in range(2018, 2024):
            raise ValueError("Closed-year weather before source read")
        for frame in (w, x, y):
            if (
                frame.grid_id.tolist() != ids
                or not frame.issue_cutoff_utc.eq(issue.isoformat()).all()
            ):
                raise ValueError("Component scope/time alignment failed")
        if w.eligible_for_training.any() or w.historical_publication_time_known.any():
            raise ValueError("Unapproved weather training/availability admission")
        if (
            not pd.to_datetime(w.source_last_timestamp_utc, utc=True)
            .eq(issue - timedelta(hours=1))
            .all()
        ):
            raise ValueError("Weather reaches past the issue time")
        source_path = (
            ROOT / "data/interim/meteorology/daily" / (issue.strftime("%Y-%m-%d") + ".csv")
        )
        raw_bytes = source_path.read_bytes()
        if hashlib.sha256(raw_bytes).hexdigest() != pins[str(source_path.relative_to(ROOT))]:
            raise ValueError("Weather source changed")
        raw = pd.read_csv(io.BytesIO(raw_bytes)).set_index("grid_id").loc[ids].reset_index()
        for name in env["weather_feature_columns"]:
            if name.startswith("rain_"):
                values = raw[name.replace("nonnegative", "raw")].copy()
                small = values.lt(0) & values.ge(-0.0001)
                severe = values.lt(-0.0001)
                values.loc[small] = 0
                values.loc[severe] = np.nan
            else:
                values = raw[name]
            np.testing.assert_allclose(w[name], values, equal_nan=True, rtol=1e-12, atol=1e-12)
            numerical_values += len(values)
        full_rows += len(w)
        past_finite = (
            x.vegetation_30d_ndmi.notna()
            & x.vegetation_60d_ndmi.notna()
            & x.vegetation_30d_support_to_aoi_ratio.gt(0)
            & x.vegetation_60d_support_to_aoi_ratio.gt(0)
        )
        weather_complete = w[env["weather_feature_columns"]].notna().all(axis=1)
        base = past_finite & y.target_observed & weather_complete
        quality = (
            base
            & w.weather_primary_eligible
            & x.vegetation_30d_support_to_aoi_ratio.ge(0.8)
            & x.vegetation_60d_support_to_aoi_ratio.ge(0.8)
            & y.target_support_to_aoi_ratio.ge(0.8)
        )
        profiles.append(
            {
                "issue_cutoff_utc": issue.isoformat(),
                "future_cutoff_utc": y.future_cutoff_utc.iloc[0],
                "issue_year": issue.year,
                "rows": len(w),
                "observed_input_target_and_weather_cells": int(base.sum()),
                "unaccepted_0p8_vegetation_full_weather_profile_cells": int(quality.sum()),
                "weather_missing_model_features": int((~weather_complete).sum()),
                "all_rows_eligible_for_training": False,
            }
        )
    if full_rows != env["weather_rows"]:
        raise ValueError("Total weather rows differ")
    output = (
        BASE
        / "monthly_ndmi_environment_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    summary = pd.DataFrame(profiles)
    summary.to_parquet(output / "date_support_profiles.parquet", index=False)
    yearly = (
        summary.groupby("issue_year")
        .sum(numeric_only=True)
        .drop(columns="all_rows_eligible_for_training")
    )
    yearly.to_csv(output / "year_support_profiles.csv")
    split_proposals = []
    for role, start, end in [
        ("train", "2018-01-01", "2022-01-01"),
        ("validation", "2022-01-01", "2023-01-01"),
        ("assessment", "2023-01-01", "2024-01-01"),
    ]:
        issues = pd.to_datetime(summary.issue_cutoff_utc, utc=True)
        futures = pd.to_datetime(summary.future_cutoff_utc, utc=True)
        role_rows = issues.ge(pd.Timestamp(start, tz="UTC")) & issues.lt(
            pd.Timestamp(end, tz="UTC")
        )
        within = role_rows & futures.le(pd.Timestamp(end, tz="UTC"))
        split_proposals.append(
            {
                "role_proposal_only": role,
                "issue_start_utc": start,
                "boundary_utc": end,
                "date_groups_with_target_within_boundary": int(within.sum()),
                "date_groups_crossing_boundary": int((role_rows & ~within).sum()),
                "potential_rows_after_boundary_purge": int(summary.loc[within, "rows"].sum()),
                "observed_input_target_weather_cells": int(
                    summary.loc[within, "observed_input_target_and_weather_cells"].sum()
                ),
                "unaccepted_0p8_full_weather_profile_cells": int(
                    summary.loc[
                        within, "unaccepted_0p8_vegetation_full_weather_profile_cells"
                    ].sum()
                ),
                "split_accepted": False,
            }
        )
    write_json(
        output / "readback.json",
        {
            "status": "all_weather_numbers_and_static_context_checked_split_proposal_only",
            "producer_sha256": digest(Path(__file__)),
            "environment_receipt_sha256": digest(ENVIRONMENT / "readback.json"),
            "vegetation_receipt_sha256": digest(VEGETATION / "readback.json"),
            "weather_rows_checked": full_rows,
            "weather_numeric_values_compared": numerical_values,
            "static_rows_checked": len(context),
            "date_groups": len(profiles),
            "profiles_artifact_sha256": digest(output / "date_support_profiles.parquet"),
            "year_summary_sha256": digest(output / "year_support_profiles.csv"),
            "new_target_temporal_split_proposal": split_proposals,
            "source_2024_vegetation_missing_from_this_component": True,
            "new_target_roles_quality_profile_or_final_merge_accepted": False,
            "new_training_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
            "elapsed_seconds": time.monotonic() - begun,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("all_weather_numbers_and_static_context_checked_split_proposal_only", flush=True)


if __name__ == "__main__":
    main()
