"""Apply selected date roles and compare unaccepted quality profiles using counts only."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_roles import selected_role
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
POLICY = ROOT / "configs/monthly_ndmi_split_direction_v1.json"
VEGETATION = BASE / "monthly_ndmi_components_v1/20261209T001622Z_2e716caf"
ENVIRONMENT = BASE / "monthly_ndmi_environment_v1/20261209T002123Z_bc6d1294"
AUDIT = BASE / "monthly_ndmi_environment_audit_v1/20261209T002425Z_1c0cb288/readback.json"


def main():
    begun = time.monotonic()
    if digest(POLICY) != "1e4fb33fd7026971b2cda8b205040fc44fe61467c52420a004e824ec106950f3":
        raise ValueError("Selected year-role direction changed")
    if digest(AUDIT) != "a36f16bab1e3a96ed1c06c1b14c14319881aa760bb3e71f2cf25493da03cb5df":
        raise ValueError("Prior independent component audit changed")
    previous = json.loads(AUDIT.read_text())
    for folder, key in [
        (VEGETATION, "vegetation_receipt_sha256"),
        (ENVIRONMENT, "environment_receipt_sha256"),
    ]:
        if digest(folder / "readback.json") != previous[key]:
            raise ValueError("Candidate component receipt changed")
        receipt = json.loads((folder / "readback.json").read_text())
        for name, item in receipt["artifacts"].items():
            if digest(folder / name) != item["sha256"]:
                raise ValueError("Candidate component changed since independent audit")
    xp = pq.ParquetFile(VEGETATION / "inputs.parquet")
    yp = pq.ParquetFile(VEGETATION / "targets.parquet")
    wp = pq.ParquetFile(ENVIRONMENT / "past_weather.parquet")
    if any(p.num_row_groups != 350 for p in (xp, yp, wp)):
        raise ValueError("Unexpected date partition count")
    date_rows, profiles = [], []
    for index in range(350):
        if time.monotonic() - begun > 180:
            raise TimeoutError("Local role/quality review exceeded 180s")
        x, y, w = [p.read_row_group(index).to_pandas() for p in (xp, yp, wp)]
        issue = pd.Timestamp(x.issue_cutoff_utc.iloc[0])
        future = pd.Timestamp(y.future_cutoff_utc.iloc[0])
        role = selected_role(issue, future)
        if (
            len(x) != 2889
            or len(y) != 2889
            or len(w) != 2889
            or not x.grid_id.equals(y.grid_id)
            or not x.grid_id.equals(w.grid_id)
            or not all(frame.issue_cutoff_utc.eq(issue.isoformat()).all() for frame in (x, y, w))
            or not y.future_cutoff_utc.eq(future.isoformat()).all()
            or any(frame.eligible_for_training.any() for frame in (x, y, w))
        ):
            raise ValueError("Component keys or current admission changed")
        date_rows.append(
            {
                "issue_cutoff_utc": issue.isoformat(),
                "future_cutoff_utc": future.isoformat(),
                "rows": len(x),
                **role,
            }
        )
        base = (
            x.vegetation_30d_ndmi.notna()
            & x.vegetation_60d_ndmi.notna()
            & y.target_observed
            & w.weather_primary_eligible
        )
        supports = [
            x.vegetation_30d_support_to_aoi_ratio,
            x.vegetation_60d_support_to_aoi_ratio,
            y.target_support_to_aoi_ratio,
        ]
        any_overshoot = x.input_support_ratio_above_one_any | y.target_support_ratio_above_one
        tests = [
            ("positive_support_full_weather", 0, False),
            ("support_0p5_full_weather", 0.5, False),
            ("support_0p8_full_weather", 0.8, False),
            ("support_0p95_full_weather", 0.95, False),
            ("support_0p8_no_overshoot_full_weather", 0.8, True),
        ]
        for name, threshold, exclude_overshoot in tests:
            mask = base.copy()
            for values in supports:
                mask &= values.gt(0) if threshold == 0 else values.ge(threshold)
            if exclude_overshoot:
                mask &= ~any_overshoot
            profiles.append(
                {
                    "issue_cutoff_utc": issue.isoformat(),
                    "role": role["role"],
                    "issue_year": issue.year,
                    "issue_month": issue.month,
                    "within_role": role["target_within_role_boundary"],
                    "profile": name,
                    "candidate_cells": int(mask.sum()),
                    "above_one_flagged_candidate_cells": int((mask & any_overshoot).sum()),
                    "primary_profile_accepted": False,
                }
            )
    dates, counts = pd.DataFrame(date_rows), pd.DataFrame(profiles)
    if dates.issue_cutoff_utc.duplicated().any():
        raise ValueError("Date role ledger repeats a key")
    within = counts.loc[counts.within_role]
    summary = (
        within.groupby(["role", "profile"])[
            ["candidate_cells", "above_one_flagged_candidate_cells"]
        ]
        .sum()
        .reset_index()
    )
    output = (
        BASE
        / "monthly_ndmi_role_quality_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    dates.to_parquet(output / "date_roles.parquet", index=False)
    counts.to_parquet(output / "quality_profile_date_counts.parquet", index=False)
    summary.to_csv(output / "quality_profile_role_summary.csv", index=False)
    within.groupby(["profile", "issue_month"])["candidate_cells"].sum().to_csv(
        output / "quality_profile_month_summary.csv"
    )
    metadata = {
        "status": "selected_year_roles_prepared_quality_profile_decision_pending",
        "producer_sha256": digest(Path(__file__)),
        "role_helper_sha256": digest(ROOT / "src/wildfire_risk_prediction/monthly_ndmi_roles.py"),
        "selected_role_direction_sha256": digest(POLICY),
        "source_audit_receipt_sha256": digest(AUDIT),
        "date_rows": len(dates),
        "within_role_date_rows": int(dates.target_within_role_boundary.sum()),
        "purged_boundary_date_rows": int((~dates.target_within_role_boundary).sum()),
        "purged_boundary_possible_cell_rows": int(
            dates.loc[~dates.target_within_role_boundary, "rows"].sum()
        ),
        "within_role_possible_cell_rows": int(
            dates.loc[dates.target_within_role_boundary, "rows"].sum()
        ),
        "source_components_modified": False,
        "primary_quality_profile_accepted": False,
        "row_level_training_eligibility_assigned": False,
        "new_model_training_scoring_or_final_merge": False,
        "2024_or_2025_scientific_values_opened": False,
        "elapsed_seconds": time.monotonic() - begun,
        "artifacts": {
            name: digest(output / name)
            for name in [
                "date_roles.parquet",
                "quality_profile_date_counts.parquet",
                "quality_profile_role_summary.csv",
                "quality_profile_month_summary.csv",
            ]
        },
    }
    write_json(output / "readback.json", metadata)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print(metadata["status"], flush=True)


if __name__ == "__main__":
    main()
