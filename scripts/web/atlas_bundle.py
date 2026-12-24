"""Compile and load public display values without shipping research archives."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from shapely.geometry import mapping

from wildfire_risk_prediction.atlas_monthly_cells import load_monthly_cells
from wildfire_risk_prediction.forest_planner import ForestPlanner, LocationIndex

WEB = Path(__file__).resolve().parents[2] / "web/forest-planner"
PUBLIC = WEB / "data"
MAP_FILES = ("atlas.webp", "atlas-roads.json", "places.json", "atlas-provinces.json")
COUNT = 2889


def encode(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def asset_hash(path):
    data = path.read_bytes()
    if path.suffix == ".json":
        data = data.replace(b"\r\n", b"\n")
    return sha256(data).hexdigest()


def export(folder):
    from scripts.web.atlas_insights import compile_insights
    from scripts.web.serve_forest_planner import ROOT, build_planner

    planner, profiles = build_planner(recorded_evidence=False)
    index = planner.locations
    cells = load_monthly_cells(ROOT, index)
    if len(cells) != 4 or len(profiles) != COUNT:
        raise ValueError("Incomplete public release")
    folder.mkdir(parents=True, exist_ok=True)
    files = {name: asset_hash(WEB / name) for name in MAP_FILES}

    def store(name, data):
        (folder / name).write_bytes(data)
        files[name] = sha256(data).hexdigest()

    # Keep one complete cell per line. Only display profiles and geometry.
    block = bytearray()
    number = 0
    for grid, geometry in zip(index.ids, index.geometries, strict=True):
        row = encode([grid, mapping(geometry), profiles[grid]]) + b"\n"
        if len(block) + len(row) > 1_500_000:
            store(f"cells-{number}.jsonl", block)
            block.clear()
            number += 1
        block.extend(row)
    store(f"cells-{number}.jsonl", block)
    store("monthly.json", encode({g: [c["point"], c["example"]] for g, c in cells.items()}))
    insights = compile_insights(index.ids, cells, files["monthly.json"])
    store("insights.json", encode(insights))
    manifest = {"version": 2, "blocks": number + 1, "sha256": files}
    (folder / "manifest.json").write_bytes(encode(manifest))
    load_bundle(folder)
    print(f"{len(profiles)} cells, {len(cells)} dated examples")


def load_bundle(folder=PUBLIC):
    manifest = json.loads((folder / "manifest.json").read_bytes())
    if manifest["version"] != 2 or not 1 <= manifest["blocks"] <= 12:
        raise ValueError("Unknown release format")

    def verified(name):
        data = (folder / name).read_bytes()
        if sha256(data).hexdigest() != manifest["sha256"][name]:
            raise ValueError(f"Atlas checksum mismatch: {name}")
        return data

    for name in MAP_FILES:
        if asset_hash(WEB / name) != manifest["sha256"][name]:
            raise ValueError(f"Atlas asset mismatch: {name}")
    profiles = {}
    features = []
    for number in range(manifest["blocks"]):
        for line in verified(f"cells-{number}.jsonl").splitlines():
            grid, geometry, profile = json.loads(line)
            features.append({"properties": {"grid_id": grid}, "geometry": geometry})
            profiles[grid] = profile
    if len(profiles) != COUNT:
        raise ValueError("Incomplete grid")
    locations = LocationIndex(features, profiles)
    cells = {}
    for grid, (point, example) in json.loads(verified("monthly.json")).items():
        if locations.resolve(point["longitude"], point["latitude"])["unique_monthly_cell"] != grid:
            raise ValueError("Monthly cell mismatch")
        geometry = locations.geometries[locations.ids.index(grid)]
        cells[grid] = {"point": point, "example": example, "geometry": mapping(geometry)}
    insights = json.loads(verified("insights.json"))
    if (
        insights["monthly_sha256"] != manifest["sha256"]["monthly.json"]
        or set(insights["explanations"]) != set(cells)
        or set(insights["profiles"]) != set(profiles)
    ):
        raise ValueError("Atlas profile mismatch")
    for grid, context in insights["profiles"].items():
        profiles[grid].update(grid=grid, **context)
    for grid, explanation in insights["explanations"].items():
        cells[grid]["example"]["explanation"] = explanation
    return ForestPlanner(locations, []), profiles, cells


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--export", type=Path, required=True, help="New directory for reviewed files"
    )
    args = parser.parse_args()
    if args.export.exists():
        parser.error("Choose an unused directory")
    export(args.export)
