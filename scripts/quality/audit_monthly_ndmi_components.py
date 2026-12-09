"""Audit every separate component row and a source-based numeric sample; no merge."""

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
SOURCE = BASE / "monthly_ndmi_components_v1/20261209T001622Z_2e716caf"


def main():
    begun = time.monotonic()
    receipt = json.loads((SOURCE / "readback.json").read_text())
    if receipt["status"] != "separate_candidate_components_complete_not_final_training_dataset":
        raise ValueError("Separate components are not complete")
    code_paths = {
        "producer_sha256": ROOT / "scripts/quality/prepare_monthly_ndmi_components.py",
        "helper_sha256": ROOT / "src/wildfire_risk_prediction/monthly_ndmi_components.py",
        "policy_sha256": ROOT / "configs/monthly_ndmi_preparation_v1.json",
    }
    if any(digest(path) != receipt[key] for key, path in code_paths.items()):
        raise ValueError("Component producer/policy identity changed")
    for name, item in receipt["artifacts"].items():
        if name not in {
            "inputs.parquet",
            "targets.parquet",
            "inputs_sample.csv",
            "targets_sample.csv",
        }:
            raise ValueError("Unexpected component artifact")
        if digest(SOURCE / name) != item["sha256"]:
            raise ValueError("Component artifact changed")
    for name, key in [
        ("partitions.json", "partitions_sha256"),
        ("source_tables.json", "source_tables_sha256"),
    ]:
        if digest(SOURCE / name) != receipt[key]:
            raise ValueError("Component provenance changed")
    parts = json.loads((SOURCE / "partitions.json").read_text())["partitions"]
    source_pins = json.loads((SOURCE / "source_tables.json").read_text())
    scope_path = BASE / "water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
    if digest(scope_path) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Scope identity changed")
    scope = pd.read_csv(scope_path)
    ids = sorted(scope.loc[scope.water_scope_included, "grid_id"])
    xp, yp = pq.ParquetFile(SOURCE / "inputs.parquet"), pq.ParquetFile(SOURCE / "targets.parquet")
    if xp.num_row_groups != 350 or yp.num_row_groups != 350 or len(parts) != 350:
        raise ValueError("Unexpected date partitions")
    allowed_x = {
        "grid_id",
        "issue_cutoff_utc",
        "known_endpoint_lead_days",
        "input_missing_any_index",
        "input_support_ratio_above_one_any",
        "historical_publication_time_known",
        "eligible_for_training",
    }
    mapping = {
        "ndvi": "ndvi_median_mean",
        "ndmi": "ndmi_median_mean",
        "support_to_aoi_ratio": "support_to_aoi_ratio",
        "valid_observation_count": "valid_observation_count_mean",
        "latest_pixel_age_days": "latest_pixel_age_mean_days",
        "median_pixel_age_days": "median_pixel_age_mean_days",
    }
    allowed_x |= {f"vegetation_{days}d_{field}" for days in (30, 60) for field in mapping}
    allowed_x |= {f"vegetation_{days}d_batch_latest_acquisition_utc" for days in (30, 60)}
    if set(xp.schema_arrow.names) != allowed_x:
        raise ValueError("Future/unknown field in input component")
    totals = {key: 0 for key in receipt["totals"]}
    seen = set()
    source_dates = 0
    sample_indices = set(np.linspace(0, 349, 21, dtype=int).tolist())
    for index, part in enumerate(parts):
        if time.monotonic() - begun > 180:
            raise TimeoutError("Independent component audit exceeded 180s")
        x, y = xp.read_row_group(index).to_pandas(), yp.read_row_group(index).to_pandas()
        issue, future = (
            pd.Timestamp(part["issue_cutoff_utc"]),
            pd.Timestamp(part["future_cutoff_utc"]),
        )
        if (
            issue in seen
            or issue.year not in range(2018, 2024)
            or future.year not in range(2018, 2024)
        ):
            raise ValueError("Duplicate/closed-year date")
        seen.add(issue)
        for frame in (x, y):
            if (
                frame.grid_id.tolist() != ids
                or not frame.issue_cutoff_utc.eq(issue.isoformat()).all()
            ):
                raise ValueError("Component keys differ from scope/calendar")
            if frame.eligible_for_training.any() or frame.historical_publication_time_known.any():
                raise ValueError("Unexpected training/availability admission")
        if (
            not x.known_endpoint_lead_days.eq((future - issue).days).all()
            or not y.future_cutoff_utc.eq(future.isoformat()).all()
            or not y.future_window_start_utc.eq((future - timedelta(days=30)).isoformat()).all()
            or future - timedelta(days=30) < issue
            or not np.isfinite(y.candidate_future_30d_ndmi).eq(y.target_observed).all()
            or not y.candidate_future_30d_ndmi.dropna().between(-1 - 1e-7, 1 + 1e-7).all()
        ):
            raise ValueError("Target interval/observability mismatch")
        observed_input = (
            x.vegetation_30d_ndmi.notna()
            & x.vegetation_60d_ndmi.notna()
            & x.vegetation_30d_support_to_aoi_ratio.gt(0)
            & x.vegetation_60d_support_to_aoi_ratio.gt(0)
        )
        values = {
            "input_rows": len(x),
            "target_rows": len(y),
            "observed_targets": int(y.target_observed.sum()),
            "missing_targets": int((~y.target_observed).sum()),
            "two_input_indices_and_target_observed": int(
                (observed_input & y.target_observed).sum()
            ),
            "input_any_index_missing": int(x.input_missing_any_index.sum()),
            "input_support_above_one": int(x.input_support_ratio_above_one_any.sum()),
            "target_support_above_one": int(y.target_support_ratio_above_one.sum()),
        }
        if any(values[key] != part[key] for key in totals):
            raise ValueError("Component partition totals differ")
        for key in totals:
            totals[key] += values[key]
        if index in sample_indices:
            for stamp, component in [(issue, x), (future, y)]:
                path = (
                    ROOT
                    / "data/interim/vegetation/full_grid_v1"
                    / (stamp.strftime("%Y-%m-%d") + "_b64")
                    / "snapshots.csv"
                )
                content = path.read_bytes()
                if (
                    hashlib.sha256(content).hexdigest()
                    != source_pins[path.relative_to(ROOT).as_posix()]
                ):
                    raise ValueError("Independent sample source changed")
                raw = pd.read_csv(io.BytesIO(content)).set_index(["grid_id", "window_days"])
                if stamp == issue:
                    for days in (30, 60):
                        original = raw.xs(days, level="window_days").loc[ids]
                        for field, raw_field in mapping.items():
                            np.testing.assert_allclose(
                                component[f"vegetation_{days}d_{field}"],
                                original[raw_field],
                                rtol=1e-12,
                                atol=1e-12,
                                equal_nan=True,
                            )
                else:
                    original = raw.xs(30, level="window_days").loc[ids]
                    for field, raw_field in {
                        "candidate_future_30d_ndmi": "ndmi_median_mean",
                        "target_support_to_aoi_ratio": "support_to_aoi_ratio",
                        "target_valid_area_m2": "valid_area_m2",
                    }.items():
                        np.testing.assert_allclose(
                            component[field],
                            original[raw_field],
                            rtol=1e-12,
                            atol=1e-12,
                            equal_nan=True,
                        )
            source_dates += 1
    if totals != receipt["totals"]:
        raise ValueError("Full totals differ from producer")
    output = (
        BASE
        / "monthly_ndmi_components_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "readback.json",
        {
            "status": "component_rows_and_source_sample_checked_not_training_admission",
            "producer_sha256": digest(Path(__file__)),
            "source_receipt_sha256": digest(SOURCE / "readback.json"),
            "date_groups_checked": len(seen),
            "totals": totals,
            "source_numeric_comparison_date_pairs": source_dates,
            "source_numeric_comparison_cell_pairs": source_dates * len(ids),
            "source_numeric_comparison_is_full_production_recalculation": False,
            "new_training_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
            "elapsed_seconds": time.monotonic() - begun,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("component_rows_and_source_sample_checked_not_training_admission", flush=True)


if __name__ == "__main__":
    main()
