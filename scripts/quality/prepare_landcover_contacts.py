"""Prepare isolated static candidate features; do not merge training data."""

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window, from_bounds
from shapely.geometry import box

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.landcover_interfaces import contact_length_m, unknown_pixel_count

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "configs/multifactor_feature_registry_v1.json"
MODULE = ROOT / "src/wildfire_risk_prediction/landcover_interfaces.py"
PREFIX = "mapped_forest_shrub_"


def main():
    config = json.loads(REGISTRY.read_text(encoding="utf-8"))["contact_measurement"]
    pins = {
        config[k]: config[k + "_sha256"] for k in ("source", "geometry", "scope", "landcover_table")
    }
    for path, expected in pins.items():
        if digest(ROOT / path) != expected:
            raise ValueError(f"Source hash mismatch: {path}")
    code_pins = {str(p.relative_to(ROOT)): digest(p) for p in (REGISTRY, MODULE, Path(__file__))}
    parts = gpd.read_file(ROOT / config["geometry"]).to_crs(6933)
    if len(parts) != 2899 or not parts.grid_id.is_unique or not parts.geometry.is_valid.all():
        raise ValueError("Unexpected AOI geometry keys")
    parts.geometry = parts.geometry.segmentize(50)
    area = dict(zip(parts.grid_id, parts.area / 1_000_000, strict=True))
    parts = parts.to_crs(3857).sort_values("grid_id")
    scope = pd.read_csv(ROOT / config["scope"]).set_index("grid_id")
    cover = pd.read_csv(ROOT / config["landcover_table"]).set_index("grid_id")
    if set(parts.grid_id) != set(scope.index) or set(scope.index) != set(cover.index):
        raise ValueError("Scope/source keys differ")
    if int(scope.water_scope_included.sum()) != 2889:
        raise ValueError("Retained scope changed")
    output = (
        ROOT
        / "outputs/reports/dataset/landcover_contacts_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    with rasterio.open(ROOT / config["source"]) as src:
        if src.crs.to_epsg() != 3857 or src.res != (100, 100):
            raise ValueError("Unexpected native grid")
        for number, record in enumerate(parts.itertuples(), 1):
            aoi = record.geometry
            raw = from_bounds(*aoi.bounds, transform=src.transform)
            left = max(0, math.floor(raw.col_off) - 1)
            top = max(0, math.floor(raw.row_off) - 1)
            right = min(src.width, math.ceil(raw.col_off + raw.width) + 1)
            bottom = min(src.height, math.ceil(raw.row_off + raw.height) + 1)
            halo_clipped = (left, top, right, bottom) != (
                math.floor(raw.col_off) - 1,
                math.floor(raw.row_off) - 1,
                math.ceil(raw.col_off + raw.width) + 1,
                math.ceil(raw.row_off + raw.height) + 1,
            )
            outside_area = aoi.difference(box(*src.bounds)).area
            window = Window(left, top, right - left, bottom - top)
            values = src.read(1, window=window)
            affine = src.window_transform(window)
            unknown = unknown_pixel_count(values, affine, aoi, src.nodata)
            complete = unknown == 0 and outside_area == 0
            row = {
                "grid_id": record.grid_id,
                "reference_year": 2017,
                "water_scope_included": bool(scope.loc[record.grid_id, "water_scope_included"]),
                "aoi_area_km2": area[record.grid_id],
                "unknown_or_nodata_aoi_pixel_count": unknown,
                "halo_clipped_at_source_extent": halo_clipped,
                "source_extent_uncovered_aoi_map_m2": outside_area,
                "native_support_complete": complete,
                "historical_release_availability_verified": False,
                "feature_status": "candidate_not_training_admitted",
            }
            for code, name in ((50, "urban"), (40, "agriculture")):
                length = contact_length_m(values, affine, aoi, src.crs, code) / 1000
                row[PREFIX + name + "_edge_km_2017"] = length if complete else np.nan
                row[PREFIX + name + "_edge_density_km_per_km2_2017"] = (
                    length / area[record.grid_id] if complete else np.nan
                )
            rows.append(row)
            if number % 500 == 0:
                print(f"Measured {number}/2899 static AOI cells", flush=True)
    frame = pd.DataFrame(rows)
    features = [c for c in frame if c.startswith(PREFIX)]
    if not (frame[features].dropna().to_numpy() >= 0).all():
        raise ValueError("Negative measured length")
    target = output / "candidate_static_contacts.csv"
    frame.to_csv(target, index=False, encoding="utf-8", float_format="%.12g")
    reread = pd.read_csv(
        target,
        dtype=dict.fromkeys(
            features + ["aoi_area_km2", "source_extent_uncovered_aoi_map_m2"], float
        ),
    )
    pd.testing.assert_frame_equal(frame, reread, check_exact=False, rtol=1e-10, atol=1e-10)
    included = frame[frame.water_scope_included]
    summary = {
        "all_aoi_cells": len(frame),
        "water_scope_retained_cells": len(included),
        "native_support_incomplete_cells": int((~frame.native_support_complete).sum()),
        "retained_cells_with_mapped_urban_contact": int((included[features[0]] > 0).sum()),
        "retained_cells_with_mapped_agriculture_contact": int((included[features[2]] > 0).sum()),
        "feature_columns": features,
        "retained_feature_quantiles": included[features].quantile([0, 0.5, 0.9, 1]).to_dict(),
    }
    for path, expected in pins.items():
        if digest(ROOT / path) != expected:
            raise ValueError("Source changed during production")
    receipt = {
        "version": "landcover_contacts_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "inputs_sha256": pins,
        "code_sha256": code_pins,
        "artifacts": {target.name: digest(target)},
        "summary": summary,
        "interpretation": config,
        "actual_ignition_or_validated_WUI": False,
        "historical_feature_availability_verified": False,
        "existing_daily_dataset_modified": False,
        "final_merge_performed": False,
        "model_fit_or_scoring": False,
        "2025_final_scientific_values_opened": False,
    }
    (output / "readback.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"output": str(output.relative_to(ROOT)), "summary": summary}), flush=True)


if __name__ == "__main__":
    main()
