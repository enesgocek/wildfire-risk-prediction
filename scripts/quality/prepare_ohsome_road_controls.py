"""Prepare independent urban controls, dates, AOI format and a small unit check."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.ohsome_controls import API, validate_plan

ROOT = Path(__file__).resolve().parents[2]
GEOMETRY = "data/interim/grid_aoi_parts.geojson"
COVER = "data/interim/grid_landcover_2017.csv"
PROVINCES = "data/raw/boundaries/gaul2025/20261014T231843Z_2271840f/provinces.geojson"
SCOPE = "outputs/reports/dataset/water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
PROBE = "outputs/reports/dataset/ohsome_road_probe_v1/20261208T175844Z_239c17bb"
PINS = {
    GEOMETRY: "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9",
    COVER: "dae1f0a1fdf07dbfa173814c7ebdc9e3c8df81809b69d6a672857111731e544c",
    PROVINCES: "ffb43d77b0e7cba1dbe3c605454e468eb46d4eaefdcc5d2ebd6612ea9e75d2fb",
    SCOPE: "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946",
    f"{PROBE}/readback.json": "72e6666e17964f9c2c5d24d07073f51f2e5b27f8588a952d918cacff020186ad",
    f"{PROBE}/response.json": "837752ccd0340b49c63f54a3be28601368ca4b579225eeebee2c857e02d37761",
}
OLD_GRID = "E6933_5K_V1_C550_R879"
DATES = ["2017-12-31T00:00:00Z", "2022-01-01T00:00:00Z"]


def main():
    for name, sha in PINS.items():
        if digest(ROOT / name) != sha:
            raise ValueError("Pinned diagnostic source changed")
    parts = gpd.read_file(ROOT / "data/interim/grid_aoi_parts.geojson").to_crs(4326)
    cover = pd.read_csv(ROOT / "data/interim/grid_landcover_2017.csv")
    scope_path = next(p for p in PINS if p.endswith("grid_water_scope.csv"))
    scope = pd.read_csv(ROOT / scope_path)
    candidates = parts.merge(
        cover[["grid_id", "urban_fraction"]], on="grid_id", validate="one_to_one"
    )
    candidates = candidates.merge(
        scope[["grid_id", "water_scope_included"]], on="grid_id", validate="one_to_one"
    )
    candidates = candidates[candidates.water_scope_included]
    candidates["aoi_area_km2"] = candidates.to_crs(6933).area / 1e6
    candidates["mapped_urban_area_km2"] = candidates.urban_fraction * candidates.aoi_area_km2
    province_path = next(p for p in PINS if p.endswith("provinces.geojson"))
    provinces = gpd.read_file(ROOT / province_path).to_crs(4326)
    controls = []
    for name in ["Antalya", "Izmir", "Mersin", "Mugla"]:
        province = provinces[provinces.GAUL1_NAME.eq(name)]
        if len(province) != 1:
            raise ValueError("Province control selection ambiguous")
        mask = candidates.representative_point().intersects(province.geometry.iloc[0])
        selected = (
            candidates[mask]
            .sort_values(["mapped_urban_area_km2", "grid_id"], ascending=[False, True])
            .iloc[0]
        )
        if selected.urban_fraction <= 0:
            raise ValueError("No mapped urban control")
        controls.append(
            {
                "id": "urban_" + name,
                "province": name,
                "grid_id": selected.grid_id,
                "urban_fraction_2017": float(selected.urban_fraction),
                "aoi_area_km2": float(selected.aoi_area_km2),
                "mapped_urban_area_km2": float(selected.mapped_urban_area_km2),
                "geometry": selected.geometry.__geo_interface__,
                "full_rectangle": selected.geometry.equals(box(*selected.geometry.bounds)),
            }
        )
    forest = parts[parts.grid_id.eq(OLD_GRID)].iloc[0]
    sites = [
        {
            "id": "original_forest",
            "grid_id": OLD_GRID,
            "geometry": forest.geometry.__geo_interface__,
        },
        *controls,
    ]
    queries = []

    def add(identifier, aoi, when, kind="json", role="site_date"):
        queries.append(
            {
                "id": identifier,
                "kind": kind,
                "role": role,
                "endpoint": API
                + (
                    "/stats/features/length.json"
                    if kind == "json"
                    else "/extraction/features.parquet"
                ),
                "body": {
                    "aoi": aoi,
                    "filter": "highway=* and geometry:line",
                    "time": when,
                    "clip": True,
                },
                "response_bytes_max": 32768 if kind == "json" else 1_500_000,
            }
        )

    for site in sites:
        for when in DATES:
            if site["id"] == "original_forest" and when == DATES[0]:
                continue  # Existing successful response is pinned; do not request it again.
            add(site["id"] + "_" + when[:10].replace("-", ""), site["geometry"], when)
    # Coastal urban AOI fragments need not be rectangular. Use an additional
    # inland cell for a genuinely equivalent polygon/bbox and metric check.
    rectangular = candidates.geometry.map(lambda g: g.equals(box(*g.bounds)))
    used = {c["grid_id"] for c in controls} | {OLD_GRID}
    eligible = candidates[rectangular & ~candidates.grid_id.isin(used)]
    selected = eligible.sort_values(["urban_fraction", "grid_id"], ascending=[False, True]).iloc[0]
    if selected.urban_fraction <= 0:
        raise ValueError("No additional rectangular mapped-urban control")
    control = {
        "grid_id": selected.grid_id,
        "urban_fraction_2017": float(selected.urban_fraction),
        "geometry": selected.geometry.__geo_interface__,
    }
    from shapely.geometry import shape

    geometry = shape(control["geometry"])
    add(
        "urban_polygon_equivalence",
        control["geometry"],
        DATES[0],
        role="same_extent_polygon_vs_bbox",
    )
    add(
        "urban_bbox_equivalence",
        list(geometry.bounds),
        DATES[0],
        role="same_extent_bbox_vs_polygon",
    )
    x, y = geometry.centroid.coords[0]
    small = [x - 0.005, y - 0.005, x + 0.005, y + 0.005]
    assert geometry.covers(box(*small))
    add("unit_sample_stats", small, DATES[0], role="same_small_extent_as_geometry_extract")
    add(
        "unit_sample_geometry",
        small,
        DATES[0],
        kind="parquet",
        role="independent_geodesic_unit_check",
    )
    plan = {
        "version": "ohsome_controls_plan_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "inputs_sha256": PINS,
        "producer_sha256": digest(Path(__file__)),
        "runner_sha256": digest(ROOT / "scripts/quality/run_ohsome_road_controls.py"),
        "helper_sha256": digest(ROOT / "src/wildfire_risk_prediction/ohsome_controls.py"),
        "queries": queries,
        "new_requests_max": len(queries),
        "total_bytes_max": 2_097_152,
        "deadline_seconds": 600,
        "socket_timeout_seconds": 30,
        "automatic_retry_or_redirect": False,
        "persistent_key": False,
        "controls_selected_by": [
            "maximum_2017_mapped_urban_area_km2_per_province",
            "grid_id_tiebreak",
            "not_road_values",
        ],
        "diagnostic_boundary_edition": "existing_GAUL2025_boundary_only",
        "urban_controls": controls,
        "additional_rectangle_control": control,
        "unit_control_site": control["grid_id"],
        "cached_original_forest_response": f"{PROBE}/response.json",
        "ready_features_or_labels_or_model_training_or_final_merge": False,
    }
    validate_plan(plan)
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_controls_plan_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    (output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(output.relative_to(ROOT)),
                "new_requests": len(queries),
                "controls": [{k: v for k, v in c.items() if k != "geometry"} for c in controls],
                "unit_control": control["grid_id"],
                "plan_sha256": digest(output / "plan.json"),
            }
        )
    )


if __name__ == "__main__":
    main()
