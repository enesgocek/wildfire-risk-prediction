"""Read back every candidate row and independently polygonize selected contacts."""

import argparse
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from pyproj import Geod, Transformer
from rasterio.windows import Window, from_bounds
from shapely.ops import transform

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]


def polygon_contact(values, affine, aoi, other_code):
    """Independent route: union class pixel polygons, intersect their boundaries."""
    unions = []
    for mask in (
        np.isin(values, [20, 111, 112, 113, 114, 115, 116, 121, 122, 123, 124, 125, 126]),
        values == other_code,
    ):
        rr, cc = np.nonzero(mask)
        x, y = affine.c + cc * affine.a, affine.f + rr * affine.e
        unions.append(shapely.union_all(shapely.box(x, y + affine.e, x + affine.a, y)))
    if any(g.is_empty for g in unions):
        return 0.0
    border = unions[0].boundary.intersection(unions[1].boundary)
    clipped = border.intersection(aoi).difference(aoi.boundary)
    if clipped.is_empty:
        return 0.0
    converted = transform(
        Transformer.from_crs(3857, 4326, always_xy=True).transform, clipped.segmentize(25)
    )
    return Geod(ellps="WGS84").geometry_length(converted) / 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run = args.run.resolve()
    run.relative_to(ROOT / "outputs/reports/dataset/landcover_contacts_v1")
    receipt_path = run / "readback.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    for name, expected in receipt["artifacts"].items():
        if digest(run / name) != expected:
            raise ValueError("Candidate artifact changed")
    for name, expected in (receipt["inputs_sha256"] | receipt["code_sha256"]).items():
        if digest(ROOT / name) != expected:
            raise ValueError(f"Pinned source changed: {name}")
    measurement = receipt["interpretation"]
    frame = pd.read_csv(run / "candidate_static_contacts.csv").set_index("grid_id")
    scope = pd.read_csv(ROOT / measurement["scope"]).set_index("grid_id")
    parts = gpd.read_file(ROOT / measurement["geometry"]).to_crs(6933).set_index("grid_id")
    if not (set(frame.index) == set(parts.index) == set(scope.index)) or not frame.index.is_unique:
        raise ValueError("Full key set or uniqueness mismatch")
    assert len(frame) == 2899 and frame.water_scope_included.sum() == 2889
    pd.testing.assert_series_equal(
        frame.water_scope_included.sort_index(), scope.water_scope_included.sort_index()
    )
    assert frame.reference_year.eq(2017).all()
    assert frame.historical_release_availability_verified.eq(False).all()
    assert frame.feature_status.eq("candidate_not_training_admitted").all()
    assert frame.native_support_complete.equals(
        frame.unknown_or_nodata_aoi_pixel_count.eq(0)
        & frame.source_extent_uncovered_aoi_map_m2.eq(0)
    )
    features = receipt["summary"]["feature_columns"]
    complete = frame.native_support_complete
    assert frame.loc[~complete, features].isna().all().all()
    assert np.isfinite(frame.loc[complete, features]).all().all()
    assert frame.loc[complete, features].ge(0).all().all()
    for kind in ("urban", "agriculture"):
        prefix = "mapped_forest_shrub_" + kind
        np.testing.assert_allclose(
            frame[prefix + "_edge_km_2017"] / frame.aoi_area_km2,
            frame[prefix + "_edge_density_km_per_km2_2017"],
            rtol=1e-10,
            atol=1e-10,
            equal_nan=True,
        )
    np.testing.assert_allclose(frame.aoi_area_km2, parts.loc[frame.index].area / 1e6, rtol=1e-10)
    chosen = set(frame.index[::151])
    for feature in features:
        chosen.add(frame[feature].idxmax())
        zeros = frame.index[frame[feature].eq(0)]
        if len(zeros):
            chosen.add(zeros[0])
    parts.geometry = parts.geometry.segmentize(50)
    parts = parts.to_crs(3857)
    results = []
    with rasterio.open(ROOT / measurement["source"]) as src:
        for key in sorted(chosen):
            aoi = parts.loc[key].geometry
            raw = from_bounds(*aoi.bounds, transform=src.transform)
            left, top = max(0, math.floor(raw.col_off) - 1), max(0, math.floor(raw.row_off) - 1)
            right = min(src.width, math.ceil(raw.col_off + raw.width) + 1)
            bottom = min(src.height, math.ceil(raw.row_off + raw.height) + 1)
            window = Window(left, top, right - left, bottom - top)
            values, affine = src.read(1, window=window), src.window_transform(window)
            for kind, code in (("urban", 50), ("agriculture", 40)):
                value = polygon_contact(values, affine, aoi, code)
                actual = frame.loc[key, "mapped_forest_shrub_" + kind + "_edge_km_2017"]
                if frame.loc[key, "native_support_complete"]:
                    np.testing.assert_allclose(actual, value, rtol=1e-8, atol=1e-8)
                    results.append(
                        {"grid_id": key, "kind": kind, "absolute_error_km": abs(actual - value)}
                    )
    summary = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "auditor_sha256": digest(Path(__file__)),
        "receipt_sha256": digest(receipt_path),
        "all_key_schema_support_density_checks_passed": True,
        "independent_polygon_method_cells": len(chosen),
        "independent_complete_support_comparisons": len(results),
        "max_absolute_error_km": max(r["absolute_error_km"] for r in results),
        "selected_checks": results,
        "classification_accuracy_or_physical_WUI_validated": False,
        "historical_availability_admitted": False,
        "final_training_merge_approved": False,
    }
    target = run / "independent_audit.json"
    with target.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "audit": str(target.relative_to(ROOT)),
                **{k: v for k, v in summary.items() if k != "selected_checks"},
            }
        )
    )


if __name__ == "__main__":
    main()
