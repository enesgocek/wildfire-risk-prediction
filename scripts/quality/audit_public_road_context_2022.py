"""Independent all-cell area/ratio and 25-cell road length checks."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Geod

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]


def inverse_length(geometry, geod):
    if geometry.is_empty:
        return 0.0
    if geometry.geom_type == "LineString":
        coordinates = np.asarray(geometry.coords)
        return float(
            np.sum(
                geod.inv(
                    coordinates[:-1, 0], coordinates[:-1, 1], coordinates[1:, 0], coordinates[1:, 1]
                )[2]
            )
        )
    if geometry.geom_type in {"MultiLineString", "GeometryCollection"}:
        return sum(inverse_length(g, geod) for g in geometry.geoms)
    return 0.0


def ring_area(geometry, geod):
    if geometry.geom_type == "MultiPolygon":
        return sum(ring_area(g, geod) for g in geometry.geoms)
    exterior = np.asarray(geometry.exterior.coords)
    result = abs(geod.polygon_area_perimeter(exterior[:, 0], exterior[:, 1])[0])
    for ring in geometry.interiors:
        coordinates = np.asarray(ring.coords)
        result -= abs(geod.polygon_area_perimeter(coordinates[:, 0], coordinates[:, 1])[0])
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    run = (ROOT / args.run).resolve()
    if not run.is_relative_to(ROOT / "outputs/reports/dataset/public_road_context_2022_v1"):
        raise ValueError("Unexpected context directory")
    receipt = json.loads((run / "readback.json").read_text(encoding="utf-8"))
    if receipt["producer_sha256"] != digest(
        ROOT / "scripts/quality/prepare_public_road_context_2022.py"
    ):
        raise ValueError("Producer changed")
    if receipt["helper_sha256"] != digest(
        ROOT / "src/wildfire_risk_prediction/mapped_road_context.py"
    ):
        raise ValueError("Helper changed")
    for name, sha in receipt["artifact_pins"].items():
        if digest(run / name) != sha:
            raise ValueError("Candidate artifact changed")
    for name, sha in receipt["spatial_input_pins"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("Spatial input changed")
    parts = gpd.read_file(ROOT / "data/interim/grid_aoi_parts.geojson").to_crs(4326)
    scope_name = next(name for name in receipt["spatial_input_pins"] if name.endswith(".csv"))
    scope = pd.read_csv(ROOT / scope_name)
    kept = set(scope.loc[scope.water_scope_included, "grid_id"])
    features = pd.read_parquet(run / "cell_road_context.parquet")
    if (
        len(features) != 2889
        or set(features.grid_id) != kept
        or features.grid_id.duplicated().any()
    ):
        raise ValueError("Context key coverage mismatch")
    if (
        features.road_absence_label_permitted.any()
        or features.physical_network_completeness_known.any()
    ):
        raise ValueError("Mapped zero was converted to a physical claim")
    if set(features.snapshot_utc) != {receipt["snapshot_utc"]}:
        raise ValueError("Source snapshot changed")
    roads = gpd.read_parquet(run / "mapped_highway_ways.parquet")
    geod = Geod(ellps="WGS84")
    cells = parts.set_index("grid_id")
    areas = np.array([ring_area(cells.loc[key].geometry, geod) / 1e6 for key in features.grid_id])
    np.testing.assert_allclose(areas, features.aoi_geodesic_area_km2, rtol=1e-10, atol=1e-10)
    np.testing.assert_allclose(
        features.mapped_highway_density_km_per_km2,
        features.mapped_highway_length_km / areas,
        rtol=1e-12,
        atol=1e-12,
    )
    if not np.isfinite(features.select_dtypes(include="number")).all().all():
        raise ValueError("Non-finite numeric feature")
    # Deliberately include high-density, small-area and zero cells; engineering
    # coverage checks are not a representative scientific validation sample.
    selected = list(
        dict.fromkeys(
            [
                *features.nlargest(5, "mapped_highway_density_km_per_km2").grid_id,
                *features.nsmallest(5, "aoi_geodesic_area_km2").grid_id,
                *features.nsmallest(5, "mapped_highway_length_km").grid_id,
                *features.sample(n=25, random_state=20261209).grid_id,
            ]
        )
    )[:25]
    comparisons = []
    for key in selected:
        geometry = cells.loc[key].geometry
        candidates = roads[roads.intersects(geometry)]  # Brute vector predicate, no STRtree lookup.
        lengths = [inverse_length(g.intersection(geometry), geod) for g in candidates.geometry]
        expected = sum(lengths) / 1000
        actual = features.loc[features.grid_id.eq(key)].iloc[0]
        np.testing.assert_allclose(expected, actual.mapped_highway_length_km, rtol=1e-10, atol=1e-9)
        if sum(value > 0 for value in lengths) != actual.intersecting_mapped_way_count:
            raise ValueError("Mapped way count mismatch")
        comparisons.append(
            {
                "grid_id": key,
                "independent_km": expected,
                "absolute_difference_km": abs(expected - actual.mapped_highway_length_km),
            }
        )
    output = (
        ROOT
        / "outputs/reports/dataset/public_road_context_2022_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "producer_sha256": digest(Path(__file__)),
        "candidate_receipt_sha256": digest(run / "readback.json"),
        "all_cell_area_and_ratio_checks": 2889,
        "independent_length_cells": len(comparisons),
        "comparisons": comparisons,
        "field_or_model_validation": False,
        "labels_training_daily_join_or_final_merge": False,
    }
    write_json(output / "readback.json", result)
    print("Inceleme klasoru:", output.relative_to(ROOT))
    print("PASS 2889_area_ratio_and_25_independent_lengths; fiziksel ag dogrulamasi degildir.")


if __name__ == "__main__":
    main()
