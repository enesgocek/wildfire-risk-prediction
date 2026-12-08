"""Independently review a user-run first road response; preserve original files."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import pandas as pd
from shapely.geometry import shape

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "outputs/reports/dataset/ohsome_road_probe_v1/20261208T175844Z_239c17bb"


def main():
    receipt = json.loads((SOURCE / "readback.json").read_text(encoding="utf-8"))
    raw = (SOURCE / "response.json").read_bytes()
    assert digest(SOURCE / "response.json") == receipt["response_sha256"]
    assert len(raw) == receipt["response_bytes"] == 175
    plan = receipt["plan"]
    assert digest(ROOT / "scripts/quality/run_ohsome_road_probe.py") == plan["producer_sha256"]
    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    assert digest(geometry) == plan["geometry_sha256"]
    parts = gpd.read_file(geometry).to_crs(4326)
    selected = parts[parts.grid_id.eq(plan["grid_id"])]
    assert len(selected) == 1
    assert selected.geometry.iloc[0].equals(shape(plan["body"]["aoi"]))
    assert plan["endpoint"] == "https://api.heigit.org/ohsome-api/v2/stats/features/length.json"
    assert plan["body"]["clip"] is True
    assert plan["body"]["filter"] == "highway=* and geometry:line"
    assert plan["body"]["time"] == "2017-12-31T00:00:00Z"
    response = json.loads(raw)
    assert response["apiVersion"] == "2.1.3"
    assert response["result"] == {"timestamp": [plan["body"]["time"]], "value": [0]}
    assert "OpenStreetMap" in response["attribution"]["text"]
    assert receipt["one_point_value_received"] == 0
    assert receipt["historical_map_coverage_or_unit_accepted"] is False
    cover_path = ROOT / "data/interim/grid_landcover_2017.csv"
    cover = pd.read_csv(cover_path).set_index("grid_id").loc[plan["grid_id"]]
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_probe_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "version": "ohsome_probe_review_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "reviewer_sha256": digest(Path(__file__)),
        "source_receipt_sha256": digest(SOURCE / "readback.json"),
        "response_sha256": digest(SOURCE / "response.json"),
        "geometry_sha256": digest(geometry),
        "landcover_table_sha256": digest(cover_path),
        "source": "user_run_local_receipt_not_a_new_assistant_API_request",
        "response_and_original_grid_time_filter_clip_checks_passed": True,
        "grid_id": plan["grid_id"],
        "map_snapshot_time": plan["body"]["time"],
        "mapped_length_raw_value": 0,
        "cell_area_km2": float(selected.to_crs(6933).area.iloc[0] / 1e6),
        "2017_cover_context": {
            name: float(cover[name])
            for name in [
                "forest_fraction",
                "shrub_fraction",
                "urban_fraction",
                "agriculture_fraction",
                "water_fraction",
            ]
        },
        "unit_demonstrated_by_this_zero_response": False,
        "zero_proves_no_physical_roads": False,
        "historical_OSM_coverage_or_final_feature_accepted": False,
        "next_diagnostic": "independent_urban_controls_dates_polygon_bbox_and_geometry_length",
        "model_or_label_or_final_merge": False,
        "2025_final_scientific_values_opened": False,
    }
    (output / "readback.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "output": str(output.relative_to(ROOT)),
                "checks_passed": True,
                "raw_value": 0,
                "road_absence_or_unit_admitted": False,
            }
        )
    )


if __name__ == "__main__":
    main()
