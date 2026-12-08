"""Prepare eight regional extracts, with a coverage proof and pinned local inputs."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import pandas as pd
from shapely.geometry import box
from shapely.ops import unary_union

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.road_region_transfer import (
    ENDPOINT,
    REGIONS,
    TIMES,
    validate_bulk_plan,
)

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "data/interim/grid_aoi_parts.geojson": "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9",  # noqa: E501
    "data/raw/boundaries/gaul2025/20261014T231843Z_2271840f/provinces.geojson": "ffb43d77b0e7cba1dbe3c605454e468eb46d4eaefdcc5d2ebd6612ea9e75d2fb",  # noqa: E501
    "outputs/reports/dataset/water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv": "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946",  # noqa: E501
}
AUDIT = "outputs/reports/dataset/ohsome_geometry_audit_v1/20261208T200342Z_95492732/readback.json"
CODE = [
    "scripts/quality/prepare_road_regional_plan.py",
    "scripts/quality/run_road_regional_transfer.py",
    "src/wildfire_risk_prediction/road_region_transfer.py",
    "src/wildfire_risk_prediction/ohsome_controls.py",
    "src/wildfire_risk_prediction/ohsome_error_diagnostics.py",
    "src/wildfire_risk_prediction/core_transfer.py",
]


def main():
    for name, sha in PINS.items():
        if digest(ROOT / name) != sha:
            raise ValueError("Pinned spatial input changed")
    audit = json.loads((ROOT / AUDIT).read_text(encoding="utf-8"))
    if not audit["nearest_integer_metre_matches_in_this_sample"]:
        raise ValueError("Unit control is incomplete")
    for name, field in [
        ("scripts/quality/audit_ohsome_geometry.py", "auditor_sha256"),
        ("src/wildfire_risk_prediction/road_measurements.py", "measurement_helper_sha256"),
    ]:
        if digest(ROOT / name) != audit[field]:
            raise ValueError("Unit audit code changed")
    parts = gpd.read_file(ROOT / next(iter(PINS))).to_crs(4326)
    provinces = gpd.read_file(ROOT / list(PINS)[1]).to_crs(4326)
    scope = pd.read_csv(ROOT / list(PINS)[2])
    if len(parts) != 2899 or parts.grid_id.duplicated().any():
        raise ValueError("Unexpected AOI keys")
    if set(parts.grid_id) != set(scope.grid_id) or scope.water_scope_included.sum() != 2889:
        raise ValueError("Unexpected retained scope")
    boxes = {}
    for name in sorted(REGIONS):
        selected = provinces[provinces.GAUL1_NAME.eq(name)]
        if len(selected) != 1:
            raise ValueError("Ambiguous province boundary")
        boxes[name] = list(selected.geometry.iloc[0].bounds)
    extent = unary_union([box(*bounds) for bounds in boxes.values()]).buffer(1e-9)
    outside = int((~parts.geometry.covered_by(extent)).sum())
    if outside:
        raise ValueError("Regional boxes do not cover the study AOI")
    plan = {
        "version": "road_regional_plan_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "source_pins": {**PINS, AUDIT: digest(ROOT / AUDIT)},
        "code_pins": {name: digest(ROOT / name) for name in CODE},
        "province_boxes": boxes,
        "body_budget_bytes": 512 * 1024**2,
        "wall_budget_seconds": 900,
        "worker_wall_seconds": 300,
        "min_request_interval_seconds": 5,
        "max_attempts": 8,
        "queries": [
            {
                "id": name + "_" + when[:10].replace("-", ""),
                "province": name,
                "endpoint": ENDPOINT,
                "max_body_bytes": 64 * 1024**2,
                "body": {
                    "aoi": boxes[name],
                    "time": when,
                    "clip": True,
                    "filter": "highway=* and geometry:line",
                },
            }
            for when in sorted(TIMES)
            for name in sorted(REGIONS)
        ],
        "coverage": {
            "all_aoi_parts": 2899,
            "retained_cells": 2889,
            "uncovered_parts": outside,
            "numerical_tolerance_degrees": 1e-9,
        },
        "limits": [
            "OSM mapped network, not complete physical road ground truth",
            "Two snapshots are not annual coverage; vintage assignment remains open",
            "Overlapping regional clips must be geometrically unioned by OSM object and version",
            "Raw source may contain contributor fields; do not print or use them as features",
            "2025 boundary edition is AOI metadata, not final-test scientific values",
            "Acquisition only: no labels, training, feature admission or final merge",
        ],
    }
    validate_bulk_plan(plan)
    output = (
        ROOT
        / "outputs/reports/dataset/road_regional_plan_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    (output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print("Plan klasoru:", output.relative_to(ROOT))
    print("8 sorgu; 2889 kapsam hucre; 512 MiB / 900 saniye; veri indirilmedi.")


if __name__ == "__main__":
    main()
