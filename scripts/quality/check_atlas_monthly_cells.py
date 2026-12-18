"""Offline replay of the four dated Atlas examples. No new training or target access."""

import argparse
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from scripts.quality.audit_izmir_usgs_landsat import summarize
from scripts.quality.recheck_mugla_ndmi_available_inputs import (
    PLAN,
    RECEIPT,
    read_landscape,
    require,
    verify_files,
)
from scripts.quality.run_landsat_spatial_compatibility import save
from scripts.quality.verify_atlas_ndmi_december_provinces import (
    NEWER,
    REFERENCE,
    output_base,
    replay_satellite,
    scope_for,
    weather_cell,
)
from scripts.web.serve_forest_planner import ROOT, build_planner, load
from wildfire_risk_prediction.atlas_monthly import utc
from wildfire_risk_prediction.atlas_monthly_cells import (
    load_monthly_cells,
    monthly_view,
    read_cell,
    series_for,
)
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.era5_land_arco_point import read_point_zip, summarize_point
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES, scheduled_endpoint


def replay_mugla():
    receipt = load(ROOT / "configs/atlas_monthly_example_v2.json")
    path = ROOT / receipt["path"]
    original = load(path, receipt["sha256"])
    info = original["weather"]
    package = path.parent / "cds_era5_land.zip"
    require(digest(package) == info["zip_sha256"], "weather_identity")
    series, _ = read_point_zip(package, cutoff=REFERENCE, **info["point"])
    weather = summarize_point(series, cutoff=REFERENCE)
    require(len(series) == 336 and weather["point_values_complete"], "incomplete_weather")

    source = load(RECEIPT)["artifacts"]["satellite_report"]
    base = (ROOT / source["path"]).parent
    verify_files(base, load(base / "readback.json", source["sha256"])["artifact_hashes"])
    with np.load(base / "weights.npz", allow_pickle=False) as data:
        weights = data["area_m2"]
    selected = {row["id"] for row in original["satellite"]["selected_scenes"]}
    catalog = load(base / "catalog.json")
    require(
        len(catalog) == len(selected) and {row["id"] for row in catalog} == selected, "scene_set"
    )
    dated = []
    for row in catalog:
        with np.load(base / (row["id"] + ".npz"), allow_pickle=False) as data:
            dated.append((utc(row["datetime"]), [data["ndvi"], data["ndmi"]]))
    windows, _ = summarize(dated, weights, pd.Series(dtype=float), reference=REFERENCE)
    require(windows == original["satellite"]["windows"], "window_mismatch")
    vegetation = {
        f"vegetation_{days}d_{index}": window[index]
        for days, window in windows.items()
        for index in ("ndvi", "ndmi")
    }
    return weather["values"] | vegetation


def replay_province(config, key, geometry):
    config = series_for(config, key)
    reference = utc(config["reference_utc"])
    spec = config["cells"][key]
    run = config["runs"][spec["run"]]
    folder = ROOT / Path(run["path"]).parent
    row = load(ROOT / run["path"], run["sha256"])["results"][key]
    package = folder / f"{key}_cds.zip"
    require(digest(package) == row["weather"]["zip_sha256"], "weather_identity")
    weather, proof = weather_cell(package, spec["grid_id"], reference)
    require(proof["pixels"] == row["weather"]["pixels"], "weather_grid_mismatch")
    path = ROOT / config["satellite"]["path"]
    satellite = load(path, config["satellite"]["sha256"])["results"][key]
    return weather | replay_satellite(path.parent / key, satellite, reference, geometry)


def prepare_candidate(config, path):
    """Test a newer pair locally without changing the site's pinned configuration."""
    base = ROOT / "outputs/reports/dataset/atlas_ndmi_dec08_v1"
    path = path.resolve()
    require(path.parent.parent == base.resolve() and path.name == "readback.json", "candidate_path")
    satellite = {
        "path": (base / "20261213T095654Z_c8e58179/satellite.json").relative_to(ROOT).as_posix(),
        "sha256": "79f0679b4aa2861b81157d5f8ecaee82550055c60711f9b153c185bb69a5365b",
    }
    report = load(path)
    require(report["satellite_sha256"] == satellite["sha256"], "unexpected_december_satellite")
    scored = {key for key, row in report["results"].items() if row["status"] == "scored"}
    require(scored and scored <= {"Antalya", "Mersin"}, "unexpected_december_scope")
    config["runs"]["dec08"] = {
        "reference_utc": NEWER.isoformat(),
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": digest(path),
        "satellite": satellite,
    }
    for key in scored:
        config["cells"][key]["run"] = "dec08"


def stage_refresh(config, report_path, satellite_path):
    """Prepare a local candidate. Never advance an unscored cell or publish automatically."""
    path, satellite_path = report_path.resolve(), satellite_path.resolve()
    require(
        path.name == "readback.json"
        and satellite_path.name == "satellite.json"
        and path.parent.parent == satellite_path.parent.parent
        and path.parent.parent
        in {output_base(NEWER.replace(day=d)).resolve() for d in (15, 22, 29)},
        "candidate_path",
    )
    report = load(path)
    reference = utc(report["reference_utc"])
    require(output_base(reference).resolve() == path.parent.parent, "wrong_reference_folder")
    proof = load(satellite_path, report["satellite_sha256"])
    scope = scope_for(reference)
    require(
        proof["coverage_only"] is False
        and utc(proof["reference_utc"]) == reference
        and report["model_sha256"] == config["model_sha256"]
        and report["target_observation_used"] is False
        and report["production_admission"] is False
        and utc(report["target_end_utc"]) == scheduled_endpoint(reference)
        and all(
            {k: row["grid_id"] for k, row in table.items()} == scope
            for table in (config["cells"], proof["results"], report["results"])
        ),
        "refresh_identity",
    )
    scored = [k for k, row in report["results"].items() if row["status"] == "scored"]
    require(
        scored
        and all(
            proof["results"][k]["status"] == "ready"
            and utc(series_for(config, k)["reference_utc"]) < reference
            and utc(report["results"][k]["issue_utc"]) <= datetime.now(UTC)
            for k in scored
        ),
        "no_valid_advance",
    )
    run = f"dec{reference.day}_{digest(path)[:12]}"
    config["runs"][run] = {
        "reference_utc": reference.isoformat(),
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": digest(path),
        "satellite": {
            "path": satellite_path.relative_to(ROOT).as_posix(),
            "sha256": report["satellite_sha256"],
        },
    }
    for key in scored:
        config["cells"][key]["run"] = run


def check_scope(index, cells):
    # A valid refresh can occur after another province's previous window closed.
    at = max(utc(c["example"]["generated_utc"]) for c in cells.values())
    expected = {key for key, cell in cells.items() if at < utc(cell["example"]["target_end_utc"])}
    matched = set()
    for grid, geometry in zip(index.ids, index.geometries, strict=True):
        point = geometry.representative_point()
        location = index.resolve(point.x, point.y)
        require(location["unique_monthly_cell"] == grid, "grid_point_mismatch")
        _, view = monthly_view(location, cells, at)
        if view is not None:
            matched.add(grid)
    require(matched == expected, "unexpected_monthly_coverage")
    return {"sampled_cells": len(index.ids), "with_estimate": len(matched)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    candidates = parser.add_mutually_exclusive_group()
    candidates.add_argument("--dec08-candidate", type=Path)
    candidates.add_argument("--refresh", type=Path, nargs=2, metavar=("READBACK", "SATELLITE"))
    args = parser.parse_args()
    config_path = ROOT / "configs/atlas_monthly_cells_v1.json"
    config = load(config_path)
    require(utc(config["reference_utc"]) == REFERENCE, "reference_changed")
    if args.dec08_candidate:
        prepare_candidate(config, args.dec08_candidate)
    if args.refresh:
        stage_refresh(config, *args.refresh)
    plan = load(PLAN)
    verify_files(ROOT, plan["input_hashes"])
    selection = load(ROOT / plan["model_selection"])
    model_path = ROOT / selection["model"]
    require(
        selection["features"] == FEATURES and digest(model_path) == config["model_sha256"],
        "model_identity",
    )
    model = XGBRegressor(n_jobs=4)
    model.load_model(model_path)
    predictor = DecodedPredictor(model, selection["output_mode"])
    planner, _ = build_planner(recorded_evidence=False)
    index = planner.locations
    cells = load_monthly_cells(ROOT, index, config=config)
    require(len(cells) == len(config["cells"]) == 4, "incomplete_scope")
    coverage = check_scope(index, cells)
    print(coverage)
    results = {}
    for key, spec in config["cells"].items():
        grid = spec["grid_id"]
        original, inputs = read_cell(ROOT, config, key)
        geometry = index.geometries[index.ids.index(grid)]
        values = (
            replay_mugla() if spec["run"] == "original" else replay_province(config, key, geometry)
        )
        values.update(read_landscape(grid))
        reference = utc(original["reference_utc"])
        values["known_endpoint_lead_days"] = (scheduled_endpoint(reference) - reference).days
        require(set(values) == set(FEATURES) and values == inputs, "input_mismatch")
        prediction = float(
            predictor.predict(
                pd.DataFrame([values], columns=FEATURES),
                iteration_range=(0, selection["tree_count"]),
            )[0]
        )
        point = cells[grid]["point"]
        location = index.resolve(point["longitude"], point["latitude"])
        _, shown = monthly_view(location, cells, utc(original["generated_utc"]))
        require(
            prediction == original["experimental_ndmi"] == shown["experimental_ndmi"],
            "replay_mismatch",
        )
        results[key] = {
            "cell": grid,
            "reference_utc": original["reference_utc"],
            "inputs_reproduced": len(inputs),
            "prediction_ndmi": prediction,
            "issue_utc": original["generated_utc"],
            "last_image_utc": original["last_image_utc"],
        }
        print(key, len(inputs), f"{prediction:.8f}")
    verify_files(ROOT, plan["input_hashes"])
    now = datetime.now(UTC)
    folder = (
        ROOT
        / "outputs/reports/dataset/atlas_monthly_cells_v1"
        / (now.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    folder.mkdir(parents=True)
    report = folder / "replay.json"
    if args.dec08_candidate or args.refresh:
        config_path = folder / "candidate.json"
        save(config_path, config)
    save(
        report,
        {
            "checked_utc": now.isoformat(),
            "coverage": coverage,
            "candidate_only": bool(args.dec08_candidate or args.refresh),
            "config_sha256": digest(config_path),
            "model_sha256": digest(model_path),
            "results": results,
            "production_admission": False,
            "target_observation_used": False,
        },
    )
    print(report.relative_to(ROOT), digest(report))


if __name__ == "__main__":
    main()
