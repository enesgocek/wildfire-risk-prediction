"""Prepare a simplified, attributed map overlay from the checked GAUL provinces."""

import argparse
import json
from pathlib import Path

from pyproj import Transformer
from shapely import coverage_is_valid, coverage_simplify, orient_polygons, set_precision
from shapely.geometry import mapping, shape
from shapely.ops import transform

from scripts.web.build_atlas_places import PROVINCES, ROOT
from wildfire_risk_prediction.core_transfer import digest

SOURCE = "FAO/GAUL/2025/level1"
TOLERANCE_M = 85
OUTPUT = ROOT / "web/forest-planner/atlas-provinces.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Checked GAUL provinces.geojson")
    args = parser.parse_args()
    source = args.source
    receipt = json.loads(source.with_name("readback.json").read_text(encoding="utf-8"))
    source_hash = digest(source)
    if (receipt["status"], receipt["source"], receipt["boundary_sha256"]) != (
        "passed",
        SOURCE,
        source_hash,
    ):
        raise ValueError("Province source identity mismatch")
    features = json.loads(source.read_text(encoding="utf-8"))["features"]
    features.sort(key=lambda feature: feature["properties"]["province"])
    names = [feature["properties"]["province"] for feature in features]
    if len(names) != len(PROVINCES) or set(names) != set(PROVINCES.values()):
        raise ValueError("Expected the four Atlas provinces")

    to_meters = Transformer.from_crs(4326, 6933, always_xy=True).transform
    to_degrees = Transformer.from_crs(6933, 4326, always_xy=True).transform
    original = [transform(to_meters, shape(feature["geometry"])) for feature in features]
    if not all(part.is_valid for part in original) or not coverage_is_valid(original):
        raise ValueError("Province boundaries must form a valid coverage")
    simplified = coverage_simplify(original, TOLERANCE_M)
    display = [
        orient_polygons(set_precision(transform(to_degrees, part), 0.00001)) for part in simplified
    ]
    if any(part.is_empty or not part.is_valid for part in display) or not coverage_is_valid(
        display
    ):
        raise ValueError("Invalid simplified province boundaries")
    overlay = {
        "type": "FeatureCollection",
        "source": SOURCE,
        "source_sha256": source_hash,
        "license": "CC-BY-4.0",
        "simplification_tolerance_m": TOLERANCE_M,
        "features": [
            {"type": "Feature", "properties": {"name": name}, "geometry": mapping(part)}
            for name, part in zip(names, display, strict=True)
        ],
    }
    OUTPUT.write_text(
        json.dumps(overlay, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    print(f"{OUTPUT.name}: {len(display)} provinces, {OUTPUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
