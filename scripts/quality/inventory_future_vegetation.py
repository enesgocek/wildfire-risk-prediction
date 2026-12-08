"""Inventory existing 2018-2023 snapshot metadata and target-window feasibility.

No model, new extraction, target assignment, or 2025 scientific-value access.
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.target_windows import overlap_days

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/interim/vegetation/full_grid_v1"


def main():
    # Select path years before opening any manifest or table. 2025 stays closed.
    paths = sorted(
        p / "manifest.json"
        for p in SOURCE.iterdir()
        if p.is_dir() and p.name[:4] in {str(y) for y in range(2018, 2024)}
    )
    records, samples, pins = [], [], {}
    quarter_keys = set()
    for path in paths:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        contract = manifest["contract"]
        day = datetime.fromisoformat(contract["target"]).date()
        if day.year not in range(2018, 2024):
            raise ValueError("Selected path has unexpected contract date")
        assert contract["source"] == "LANDSAT/LC08/C02/T1_L2"
        assert contract["windows"] == [30, 60]
        assert manifest["final_test_accessed"] is False
        pins[str(path.relative_to(ROOT))] = digest(path)
        table = ROOT / manifest["table"]
        table.resolve().relative_to(SOURCE.resolve())
        if table.parent != path.parent or not table.is_file():
            raise ValueError("Snapshot table path mismatch or missing")
        key = (day.year, (day.month - 1) // 3)
        sampled = key not in quarter_keys
        if sampled:
            quarter_keys.add(key)
            if digest(table) != manifest["table_sha256"]:
                raise ValueError("Sample table hash mismatch")
            pins[str(table.relative_to(ROOT))] = manifest["table_sha256"]
            frame = pd.read_csv(table)
            if len(frame) != manifest["rows"] or frame.duplicated(["grid_id", "window_days"]).any():
                raise ValueError("Sample schema or key mismatch")
            assert frame.window_days.isin([30, 60]).all()
            assert pd.to_datetime(frame.snapshot_cutoff_utc, utc=True).dt.date.eq(day).all()
            assert frame.available_at.isna().all()
            for window in (30, 60):
                part = frame[frame.window_days.eq(window)]
                cutoff = pd.to_datetime(part.snapshot_cutoff_utc, utc=True)
                start = pd.to_datetime(part.window_start_utc, utc=True)
                assert (cutoff - start).dt.total_seconds().eq(window * 86400).all()
                latest = pd.to_datetime(
                    part.source_acquisition_latest_utc, utc=True, format="ISO8601"
                )
                assert ((latest >= start) & (latest < cutoff) | latest.isna()).all()
                ndmi = pd.to_numeric(part.ndmi_median_mean, errors="raise")
                valid = np.isfinite(ndmi) & part.support_to_aoi_ratio.gt(0)
                samples.append(
                    {
                        "cutoff": str(day),
                        "window_days": window,
                        "cells": len(part),
                        "cells_with_finite_NDMI_and_positive_support": int(valid.sum()),
                        "complete_scientific_target_admission": False,
                    }
                )
        records.append(
            {
                "cutoff": str(day),
                "year": day.year,
                "rows_declared": manifest["rows"],
                "manifest": str(path.relative_to(ROOT)),
                "manifest_sha256": pins[str(path.relative_to(ROOT))],
                "table": str(table.relative_to(ROOT)),
                "table_sha256_declared": manifest["table_sha256"],
                "table_bytes_verified_in_this_run": sampled,
                "historical_availability_verified": manifest["historical_availability_verified"],
                "has_per_pixel_source_image_identity_list": False,
            }
        )
    scenario = []
    issue = datetime(2022, 6, 1, tzinfo=UTC)
    for lead in (1, 7, 14, 30, 60):
        for target_window in (30, 60):
            overlap = overlap_days(issue, 60, lead, target_window)
            scenario.append(
                {
                    "lead_days": lead,
                    "existing_target_summary_window_days": target_window,
                    "overlap_with_current_60d_input_days": overlap,
                    "time_window_disjoint": overlap == 0,
                    "exact_required_future_cutoff_exists_for_example_2022_06_01": (
                        issue + pd.Timedelta(days=lead)
                    )
                    .date()
                    .isoformat()
                    in {r["cutoff"] for r in records},
                    "accepted_target": False,
                }
            )
    output = (
        ROOT
        / "outputs/reports/dataset/future_vegetation_inventory_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    tables = {
        "snapshot_inventory.csv": records,
        "quarterly_support_sample.csv": samples,
        "candidate_window_overlap.csv": scenario,
    }
    artifacts = {}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(output / name, index=False, encoding="utf-8")
        artifacts[name] = digest(output / name)
    receipt = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "version": "future_vegetation_inventory_v1",
        "producer_sha256": digest(Path(__file__)),
        "window_helper_sha256": digest(ROOT / "src/wildfire_risk_prediction/target_windows.py"),
        "metadata_and_sample_inputs_sha256": pins,
        "artifacts": artifacts,
        "snapshots_metadata_inventoried": len(records),
        "snapshot_counts_by_year": pd.DataFrame(records).groupby("year").size().to_dict(),
        "quarterly_tables_verified": len(quarter_keys),
        "sample_cell_window_rows_checked": sum(r["cells"] for r in samples),
        "source_conditioned_old_44082_calendar_used": False,
        "all_355_snapshot_table_bytes_verified": False,
        "new_labels_created": False,
        "target_or_horizon_accepted": False,
        "2025_final_scientific_values_opened": False,
        "model_fit_or_scoring": False,
        "open_conditions": [
            "choose_target_relevant_to_selected_product_before_dataset_finalization",
            "7_or_14_day_future_NDMI_cannot_reuse_overlapping_30_or_60_day_summaries",
            "short_nonoverlapping_target_needs_new_source_reduction_not_summary_subtraction",
            "verify_full_source_QA_support_and_actual_availability_before_label_admission",
            "source_table_metadata_does_not_supply_per_pixel_image_id_lists",
            "schedule_exact_cutoff_support_and_temporal_split_needs_review",
        ],
    }
    (output / "readback.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(output.relative_to(ROOT)),
                "snapshots": len(records),
                "quarterly_tables": len(quarter_keys),
                "sample_cell_window_rows": receipt["sample_cell_window_rows_checked"],
            }
        )
    )


if __name__ == "__main__":
    main()
