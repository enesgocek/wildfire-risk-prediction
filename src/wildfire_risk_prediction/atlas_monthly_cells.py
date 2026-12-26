"""Serve dated, hash-bound NDMI examples only inside their actual support cells."""

import json
import math
from datetime import timedelta
from pathlib import Path

from shapely.geometry import mapping

from wildfire_risk_prediction.atlas_monthly import CELL, dated_example, read_artifact, utc

USGS_CHECKSUM_ASSETS = {"red", "nir08", "swir16", "qa_pixel", "qa_radsat", "MTL.txt"}


def official_scenes(record, catalogue, reference):
    """Match local files to the fingerprints in the dated USGS catalogue."""
    supplement = record.get("official_supplement", {})
    if set(record.get("missing_in_mirror", [])) != set(supplement):
        raise ValueError("unresolved Landsat scenes")
    matched = {}
    for item in catalogue["features"]:
        scene_id = item["id"]
        if scene_id not in supplement:
            continue
        properties = item["properties"]
        acquired = utc(properties["datetime"])
        created, updated = (utc(properties[key]) for key in ("created", "updated"))
        checksums = supplement[scene_id]
        if (
            scene_id in matched
            or not reference - timedelta(days=60) <= acquired <= created <= updated < reference
            or utc(record["selected_scene_timestamps"][scene_id]) != updated
            or set(checksums) != USGS_CHECKSUM_ASSETS
            or any(
                len(value) != 132
                or not value.startswith("1340")
                or item["assets"][key]["file:checksum"] != value
                for key, value in checksums.items()
            )
        ):
            raise ValueError("invalid USGS scene identity or timing")
        matched[scene_id] = item
    if matched.keys() != supplement.keys():
        raise ValueError("missing official catalogue scene")
    return matched


def province_example(key, config, report, satellite, inputs, catalogue, official=None):
    cell = config["cells"][key]
    row = report["results"][key]
    scenes = satellite["results"][key]
    reference = utc(config["reference_utc"])
    start, end = utc(report["target_start_utc"]), utc(report["target_end_utc"])
    issued = utc(row["issue_utc"])
    weather = row["weather"]
    windows = scenes["windows"]
    past, predicted = row["past_30d_ndmi"], row["predicted_30d_ndmi"]
    if not (
        row["grid_id"] == scenes["grid_id"] == cell["grid_id"]
        and row["status"] == "scored"
        and scenes["status"] == "ready"
        and not satellite.get("coverage_only")
        and report["target_observation_used"] is False
        and report["production_admission"] is False
        and report["model_sha256"] == config["model_sha256"]
        and report["satellite_sha256"] == config["satellite"]["sha256"]
        and utc(report["reference_utc"]) == utc(satellite["reference_utc"]) == reference
        and start == reference + timedelta(days=1)
        and end == start + timedelta(days=30)
        and reference <= utc(weather["observed_by_utc"]) < issued < end
        and reference <= utc(scenes["observed_by_utc"]) < issued
        and utc(weather["last_sample_utc"]) == reference - timedelta(hours=1)
        and weather["complete_hours_per_variable_per_pixel"] == 336
        and math.isclose(weather["area_support"], 1.0, abs_tol=1e-7, rel_tol=0)
        and row["satellite_windows"] == windows
        and all(0.8 <= windows[k]["support"] <= 1.0000001 for k in ("30", "60"))
        and len(inputs) == 28
        and all(type(v) in (int, float) and math.isfinite(v) for v in inputs.values())
        and inputs["known_endpoint_lead_days"] == (end - reference).days
        and inputs["vegetation_30d_ndmi"] == past == windows["30"]["ndmi"]
        and -1 <= past <= 1
        and -1 <= predicted <= 1
    ):
        raise ValueError("NDMI input, identity or timing mismatch")
    # Only acquisitions behind the two summaries count, not later catalogue additions.
    selected = scenes["selected_scene_timestamps"]
    official_rows = official_scenes(scenes, official or {"features": []}, reference)
    acquisitions = {}
    for scene in [*catalogue["features"], *official_rows.values()]:
        if scene["id"] in selected:
            acquired = utc(scene["properties"]["datetime"])
            if (
                not reference - timedelta(days=60)
                <= acquired
                <= utc(selected[scene["id"]])
                < reference
            ):
                raise ValueError("scene unavailable at reference")
            if scene["id"] in acquisitions:
                raise ValueError("duplicate acquisition")
            acquisitions[scene["id"]] = acquired
    if not acquisitions or acquisitions.keys() != selected.keys():
        raise ValueError("incomplete acquisition times")
    for days in (30, 60):
        n = sum(t >= reference - timedelta(days=days) for t in acquisitions.values())
        if n == 0 or n != windows[str(days)]["scenes"]:
            raise ValueError("inconsistent satellite windows")
    contributing = acquisitions
    if official_rows:
        fractions = scenes["scene_valid_area_fraction"]
        if fractions.keys() != acquisitions.keys() or any(
            not 0 <= value <= 1 for value in fractions.values()
        ):
            raise ValueError("inconsistent satellite coverage")
        contributing = {key: value for key, value in acquisitions.items() if fractions[key] > 0}
        if not contributing:
            raise ValueError("no contributing image")
    return {
        "state": "single_cell_experimental_example",
        "reference_utc": reference.isoformat(),
        "target_start_utc": start.isoformat(),
        "target_end_utc": end.isoformat(),
        "generated_utc": issued.isoformat(),
        "last_image_utc": max(contributing.values()).isoformat(),
        "past_ndmi": past,
        "experimental_ndmi": predicted,
    }


def series_for(config, key):
    """Keep the reference and its satellite evidence together for each forecast run."""
    run = config["cells"][key]["run"]
    if run == "original":
        return config
    receipt = config["runs"][run]
    if "reference_utc" not in receipt and "satellite" not in receipt:
        return config
    return {**config, "reference_utc": receipt["reference_utc"], "satellite": receipt["satellite"]}


def read_cell(root, config, key):
    config = series_for(config, key)
    cell = config["cells"][key]
    if cell["run"] == "original":
        receipt = json.loads((root / "configs/atlas_monthly_example_v2.json").read_bytes())
        if (
            key != "Mugla"
            or cell["grid_id"] != CELL
            or config["model_sha256"] != receipt["model_sha256"]
            or config["reference_utc"] != receipt["reference_utc"]
        ):
            raise ValueError("original example does not match the series")
        record = read_artifact(root, receipt)
        folder = root / Path(receipt["path"]).parent
        inputs = read_artifact(folder, {"path": "inputs.json", "sha256": receipt["inputs_sha256"]})
        return dated_example(record, receipt), inputs
    run = config["runs"][cell["run"]]
    report = read_artifact(root, run)
    satellite = read_artifact(root, config["satellite"])
    inputs = read_artifact(
        root / Path(run["path"]).parent,
        {"path": f"{key}_inputs.json", "sha256": report["results"][key]["inputs_sha256"]},
    )
    catalogue = read_artifact(
        root / Path(config["satellite"]["path"]).parent / key,
        {
            "path": "mirror_catalog.json",
            "sha256": satellite["results"][key]["mirror_catalogue"]["sha256"],
        },
    )
    row = satellite["results"][key]
    official = None
    if row.get("official_supplement"):
        official = read_artifact(
            root / Path(config["satellite"]["path"]).parent / key,
            {"path": "usgs_catalog.json", "sha256": row["official_catalogue"]["sha256"]},
        )
    return province_example(key, config, report, satellite, inputs, catalogue, official), inputs


def load_monthly_cells(root, locations, *, config=None):
    if config is None:
        config = json.loads((root / "configs/atlas_monthly_cells_v1.json").read_bytes())
    cells = {}
    for key, spec in config["cells"].items():
        try:
            data, _ = read_cell(root, config, key)
            grid = spec["grid_id"]
            geometry = locations.geometries[locations.ids.index(grid)]
            point = geometry.representative_point()
            lon, lat = round(point.x, 6), round(point.y, 6)
            if locations.resolve(lon, lat)["unique_monthly_cell"] != grid or grid in cells:
                raise ValueError("invalid monthly point")
            cells[grid] = {
                "point": {"name": spec["name"], "longitude": lon, "latitude": lat},
                "geometry": mapping(geometry),
                "example": data,
            }
        except (KeyError, OSError, ValueError, TypeError, OverflowError):
            # A broken province archive must not disable other locations or daily data.
            print(f"Monthly record unavailable for {key}.", flush=True)
    return cells


def monthly_view(location, cells, now, *, archived=False):
    points, context = [], None
    for grid, cell in cells.items():
        example = cell["example"]
        if now < utc(example["generated_utc"]) or (
            not archived and now >= utc(example["target_end_utc"])
        ):
            continue
        active = location["unique_monthly_cell"] == grid
        points.append({**cell["point"], "active": active})
        if active:
            context = {
                **example,
                "reference_age_days": (now - utc(example["reference_utc"])).days,
                "geometry": cell["geometry"],
                "archived": archived,
                "message": f"{cell['point']['name']} · Haritada işaretli 5 km’lik örnek hücre",
            }
    return points, context
