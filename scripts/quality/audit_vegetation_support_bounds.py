"""Quantify raster/vector support overshoot without clipping or accepting labels."""

import hashlib
import io
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
SOURCE = (
    ROOT / "outputs/reports/dataset/full_vegetation_source_audit_v1" / "20261208T235815Z_3fe7713f"
)
SCOPE = (
    ROOT / "outputs/reports/dataset/water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
)


def main():
    begun = time.monotonic()
    if digest(SOURCE / "readback.json") != (
        "12555904b2b00f92de4b6640eee8cd1016404b8b95f12301b387a18cdc6e349c"
    ):
        raise ValueError("Full source-audit receipt changed")
    if digest(SCOPE) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Scope identity changed")
    receipt = json.loads((SOURCE / "readback.json").read_text())
    if digest(SOURCE / "source_pins.jsonl") != receipt["source_pins_sha256"]:
        raise ValueError("Source pins changed")
    pins = [json.loads(line) for line in (SOURCE / "source_pins.jsonl").read_text().splitlines()]
    scope = pd.read_csv(SCOPE).set_index("grid_id")
    rows = []
    tables_checked = 0
    for pin in pins:
        name = pin["path"].replace("\\", "/")
        if not name.endswith("/snapshots.csv"):
            continue
        if time.monotonic() - begun > 180:
            raise TimeoutError("Support audit exceeded local 180s window")
        path = ROOT / name
        if not name.startswith("data/interim/vegetation/full_grid_v1/") or path.parent.name[
            :4
        ] not in {str(y) for y in range(2018, 2024)}:
            raise ValueError("Unexpected source period/path")
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != pin["sha256"]:
            raise ValueError("Source table changed")
        frame = pd.read_csv(
            io.BytesIO(content),
            usecols=[
                "grid_id",
                "window_days",
                "valid_area_m2",
                "aoi_area_m2",
                "support_to_aoi_ratio",
            ],
        )
        high = frame.loc[frame.support_to_aoi_ratio.gt(1 + 1e-7)].copy()
        high["cutoff"] = path.parent.name[:10]
        high["retained_scope"] = high.grid_id.map(scope.water_scope_included)
        rows.append(high)
        tables_checked += 1
    if tables_checked != 355:
        raise ValueError("Incomplete allowed-period support audit")
    high = pd.concat(rows, ignore_index=True)
    counts = high.groupby("window_days").size().to_dict()
    previous = pd.read_parquet(SOURCE / "snapshot_checks.parquet")
    expected = previous.groupby("window_days").support_above_one_count.sum().to_dict()
    if counts != expected:
        raise ValueError("Independent overshoot counts differ")
    groups = {}
    for label, subset in [
        ("all_sources", high),
        ("retained_2889", high.loc[high.retained_scope]),
        ("excluded_10", high.loc[~high.retained_scope]),
    ]:
        groups[label] = {
            "cell_window_rows_above_one_plus_1e_7": len(subset),
            "distinct_cells": subset.grid_id.nunique(),
            "ratio_quantiles_among_overshoot_rows": {
                str(q): float(subset.support_to_aoi_ratio.quantile(q))
                for q in (0, 0.5, 0.9, 0.99, 1)
            },
            "rows_above_threshold": {
                str(v): int(subset.support_to_aoi_ratio.gt(v).sum())
                for v in (1.001, 1.01, 1.05, 1.1)
            },
            "highest_ratio_row": subset.nlargest(1, "support_to_aoi_ratio").to_dict("records"),
        }
    output = (
        ROOT
        / "outputs/reports/dataset/vegetation_support_bounds_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    high.to_parquet(output / "support_overshoot_rows.parquet", index=False)
    write_json(
        output / "readback.json",
        {
            "status": "support_overshoot_quantified_not_clipped_or_quality_admitted",
            "producer_sha256": digest(Path(__file__)),
            "source_receipt_sha256": digest(SOURCE / "readback.json"),
            "tables_checked": tables_checked,
            "groups": groups,
            "overshoot_artifact_sha256": digest(output / "support_overshoot_rows.parquet"),
            "observed_cause_independently_proven": False,
            "ratio_is_literal_valid_area_percent": False,
            "new_labels_model_fit_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
            "elapsed_seconds": time.monotonic() - begun,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("support_overshoot_quantified_not_clipped_or_quality_admitted", flush=True)


if __name__ == "__main__":
    main()
