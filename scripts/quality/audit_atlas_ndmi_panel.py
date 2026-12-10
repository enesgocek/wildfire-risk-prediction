"""Replay frozen 2022 NDMI inputs across a small Landsat source panel."""

import argparse
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from shapely.geometry import shape
from xgboost import XGBRegressor

from scripts.quality.audit_atlas_autumn_ndmi import CELLS, REFERENCE, local_arrays
from scripts.quality.audit_izmir_usgs_landsat import (
    BANDS,
    PRODUCTS,
    STAC,
    LocalRasters,
    checked_scene,
    expected_paths,
    grid_for,
    summarize,
    validate_local_product,
)
from scripts.quality.probe_official_landsat_freshness import API
from scripts.quality.run_landsat_spatial_compatibility import ASSETS, read_scene, save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction import landsat_local_pilot as local
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES

PANEL = CELLS | {"Izmir_komsu": "E6933_5K_V1_C525_R903", "Mugla_atlas": "E6933_5K_V1_C546_R883"}
SUMMER = datetime(2022, 7, 1, tzinfo=UTC)
AUTUMN = datetime(2022, 11, 22, tzinfo=UTC)
PERIODS = {"summer": (SUMMER,), "autumn": (AUTUMN, REFERENCE)}
REPORTS = ROOT / "outputs/reports/dataset"
JULY = REPORTS / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00"
JULY_ARRAYS = REPORTS / "landsat_manual_continuation_v2/20261208T122339Z_46c06292"
AUTUMN_CACHE = REPORTS / "atlas_autumn_ndmi_v1"
USGS_COPY_REPORT = (
    REPORTS / "atlas_izmir_usgs_adjustment_v1/20261210T004850Z_68ebaa12/readback.json"
)
USGS_COPY_SHA = "619d16c19b85db2a5b170aef7b3d831671aec9fd2965483be0e4e4448d8590e6"
PANEL_INBOX = ROOT / "data/raw/external/landsat_ndmi_panel_2022"
PRODUCT_ID = re.compile(r"(LC08_L2(?:SP|SR)_\d{6}_\d{8})(?:_\d{8})?_02_T1(?:_SR)?$")
SOURCES = {
    "mirror": ("https://planetarycomputer.microsoft.com/api/stac/v1", "landsat-c2-l2"),
    "usgs": (API, "landsat-c2l2-sr"),
}


def sample_inputs():
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    base = ROOT / release["dataset_path"]
    manifest = load(base / "manifest.json", release["dataset_manifest_sha256"])
    data = base / "tuning.parquet"
    identity = manifest["artifacts"][data.name]["sha256"]
    local.require(digest(data) == identity, "archive_identity")
    table = (
        pq.read_table(
            data,
            columns=["grid_id", "issue_cutoff_utc", *FEATURES],
            filters=[
                ("grid_id", "in", list(PANEL.values())),
                ("issue_cutoff_utc", "in", [x.isoformat() for x in (SUMMER, AUTUMN, REFERENCE)]),
            ],
        )
        .to_pandas()
        .set_index(["grid_id", "issue_cutoff_utc"], verify_integrity=True)
    )
    local.require(np.isfinite(table[FEATURES].to_numpy()).all(), "archive_nonfinite")
    return table, identity


def catalogue(provider, geo, dates, folder, retained, *, local_only):
    api, collection = SOURCES[provider]
    start, end = dates[0] - timedelta(days=60), dates[-1]
    params = {
        "collections": collection,
        "bbox": ",".join(map(str, geo.bounds)),
        "datetime": f"{start:%Y-%m-%dT%H:%M:%SZ}/{end:%Y-%m-%dT%H:%M:%SZ}",
        "limit": 100,
    }
    path = folder / f"{provider}_catalog.json"
    retained_path = next((p / path.name for p in retained if (p / path.name).is_file()), None)
    cap = 2 * 1024**2
    if retained_path and retained_path.is_file():
        local.require(retained_path.stat().st_size <= cap, "retained_catalog_response_size")
        raw = retained_path.read_bytes()
    else:
        local.require(not local_only, "retained_catalog_missing")
        with requests.get(
            api + "/search?" + urlencode(params),
            stream=True,
            timeout=(5, 16),
            allow_redirects=False,
        ) as response:
            local.require(response.status_code == 200, f"catalog_http_{response.status_code}")
            raw = bytearray()
            for chunk in response.iter_content(32768):
                local.require(len(raw) + len(chunk) <= cap, "catalog_response_size")
                raw.extend(chunk)
    path.write_bytes(raw)
    result = load(path)
    returned = len(result["features"])
    known_count = result.get("numberMatched")
    complete = (
        known_count == result.get("numberReturned") == returned
        if known_count is not None
        else not any(link.get("rel") == "next" for link in result["links"])
    )
    local.require(complete, "catalog_incomplete_page")
    rows = {}
    for item in result["features"]:
        hit = PRODUCT_ID.fullmatch(item["id"])
        if hit is None or not shape(item["geometry"]).intersects(geo):
            continue
        stamp = datetime.fromisoformat(item["properties"]["datetime"])
        if not start <= stamp < end:
            continue
        key = hit[1].replace("_L2SR_", "_L2SP_")
        local.require(key not in rows, "catalog_duplicate_acquisition")
        row = {"id": item["id"], "datetime": stamp.isoformat()}
        if provider == "mirror":
            row["assets"] = {key: local.unsigned(item["assets"][key]["href"]) for key in ASSETS}
            local.require(
                all(
                    urlsplit(href).hostname == "landsateuwest.blob.core.windows.net"
                    for href in row["assets"].values()
                ),
                "unexpected_mirror_asset_host",
            )
        rows[key] = row
    return rows, {
        "sha256": digest(path),
        "bytes": len(raw),
        "params": params,
        "retained": bool(retained_path and retained_path.is_file()),
    }


def within(rows, date):
    start = date - timedelta(days=60)
    return {
        key: rec
        for key, rec in rows.items()
        if start <= datetime.fromisoformat(rec["datetime"]) < date
    }


def cached_arrays(cell, period, scenes, weights, retained):
    if period == "summer":
        folders = [JULY_ARRAYS / cell, JULY / cell]
    else:
        folders = [p / cell for p in sorted(AUTUMN_CACHE.iterdir(), reverse=True)]
    folders = [*retained, *folders]
    arrays, identity = {}, {}
    for key, scene in scenes.items():
        file = next(
            (f / (scene["id"] + ".npz") for f in folders if (f / (scene["id"] + ".npz")).is_file()),
            None,
        )
        if file is None:
            continue
        with np.load(file, allow_pickle=False) as saved:
            pair = [saved["ndvi"], saved["ndmi"]]
        local.require(all(values.shape == weights.shape for values in pair), "cached_grid_shape")
        arrays[key] = pair
        identity[file.relative_to(ROOT).as_posix()] = digest(file)
    return arrays, identity


def calculate(date, original, available, scenes, weights, predictor, args):
    dated = [
        (datetime.fromisoformat(scenes[key]["datetime"]), pair)
        for key, pair in sorted(available.items())
    ]
    if not any(date - timedelta(days=30) <= day < date for day, _ in dated):
        return {"windows": None, "prediction": None}
    windows, row = summarize(dated, weights, original, reference=date)
    result = {"windows": windows, "prediction": None}
    if row is not None:
        before, after = predictor.predict(
            pd.DataFrame([original, row], columns=FEATURES), iteration_range=(0, args["tree_count"])
        )
        result["prediction"] = {
            "archive": float(before),
            "local": float(after),
            "delta_ndmi": float(after - before),
        }
    return result


def run_period(
    cell, geo, period, folder, table, predictor, selection, raw_hashes, retained, *, local_only
):
    dates = PERIODS[period]
    totals = {"catalogues": {}, "dates": {}}
    catalogs = {}
    for provider in SOURCES:
        try:
            catalogs[provider], totals["catalogues"][provider] = catalogue(
                provider, geo, dates, folder, retained, local_only=local_only
            )
        except (local.PilotStop, requests.RequestException) as exc:
            totals["catalogues"][provider] = {
                "stop": str(exc) if isinstance(exc, local.PilotStop) else type(exc).__name__
            }
    if "mirror" not in catalogs:
        return totals
    mirror, official = catalogs["mirror"], catalogs.get("usgs")
    affine, weights = grid_for(geo)
    arrays, totals["cached_sha256"] = cached_arrays(cell, period, mirror, weights, retained)
    missing = {key: rec for key, rec in mirror.items() if key not in arrays}
    if missing and not local_only:
        stamp = datetime.now(UTC)
        http = local.BudgetHTTP(
            {
                "original_probe_start_utc": stamp.isoformat(),
                "max_body_bytes": 32 * 1024**2,
                "max_requests": 400,
                "max_seconds": 135,
                "prior_probe_body_bytes": 0,
                "prior_probe_request_attempts": 0,
            },
            folder,
        )
        try:
            local_arrays(geo, list(missing.values()), http, folder)
        except local.PilotStop as exc:
            totals["raster_stop"] = str(exc)
        for key, scene in missing.items():
            file = folder / (scene["id"] + ".npz")
            if file.is_file():
                with np.load(file, allow_pickle=False) as saved:
                    arrays[key] = [saved["ndvi"], saved["ndmi"]]
        totals["raster_transfer"] = {"requests": http.requests, "bytes": http.bytes}
    totals["new_array_sha256"] = {p.name: digest(p) for p in sorted(folder.glob("*.npz"))}
    recovered = {}
    for product, (row, stac_hash) in PRODUCTS.items():
        key = PRODUCT_ID.fullmatch(product)[1]
        if official is None or key not in official or key in arrays:
            continue
        # The confirmed November files are local. The original test required full footprint.
        item = load(STAC / f"{product}_STAC.json", stac_hash)
        if not shape(item["geometry"]).covers(geo):
            continue
        files = expected_paths(product, Path.home() / "Downloads")
        local.require(
            all(digest(p) == raw_hashes[p.name] for p in files.values()), "usgs_local_hash"
        )
        exact = checked_scene(files, product, row, stac_hash, geo)
        recovered[key] = read_scene(exact, geo, affine, weights, LocalRasters(), folder)
    totals["additional_local_file_sha256"] = {}
    if official is not None:
        usgs_items = {item["id"]: item for item in load(folder / "usgs_catalog.json")["features"]}
        for key in sorted(official.keys() - arrays.keys() - recovered.keys()):
            source = official[key]
            product = source["id"].removesuffix("_SR")
            expected_suffixes = [suffix for suffix, _ in BANDS.values()] + ["MTL.txt"]
            files = {suffix: PANEL_INBOX / f"{product}_{suffix}" for suffix in expected_suffixes}
            if not all(path.is_file() for path in files.values()):
                continue
            identities = {path.name: digest(path) for path in files.values()}
            exact = validate_local_product(
                files, usgs_items[source["id"]], product, geo, require_full_footprint=False
            )
            recovered[key] = read_scene(exact, geo, affine, weights, LocalRasters(), folder)
            local.require(
                identities == {p.name: digest(p) for p in files.values()}, "local_file_changed"
            )
            totals["additional_local_file_sha256"].update(identities)
    totals["usgs_array_sha256"] = {
        p.name: digest(p)
        for p in sorted(folder.glob("*.npz"))
        if p.name not in totals["new_array_sha256"]
    }

    for date in dates:
        record = totals["dates"].setdefault(date.date().isoformat(), {})
        index = (cell, date.isoformat())
        if index not in table.index:
            record["stop"] = "no_accepted_2022_record"
            continue

        old = table.loc[index, FEATURES]
        in_mirror = within(mirror, date)
        mirror_arrays = {key: arrays[key] for key in in_mirror if key in arrays}
        record["missing_mirror_rasters"] = [
            r["id"] for k, r in in_mirror.items() if k not in arrays
        ]
        record["mirror"] = calculate(
            date, old, mirror_arrays, in_mirror, weights, predictor, selection
        )
        if official is None:
            continue
        in_usgs = within(official, date)
        all_arrays = arrays | recovered
        official_arrays = {key: all_arrays[key] for key in in_usgs if key in all_arrays}
        record["only_usgs"] = [r["id"] for k, r in in_usgs.items() if k not in in_mirror]
        record["only_mirror"] = [r["id"] for k, r in in_mirror.items() if k not in in_usgs]
        record["missing_usgs_rasters"] = [
            r["id"] for k, r in in_usgs.items() if k not in all_arrays
        ]
        record["recovered_usgs"] = [r["id"] for k, r in in_usgs.items() if k in recovered]
        record["usgs_inventory"] = calculate(
            date, old, official_arrays, in_usgs, weights, predictor, selection
        )
        # The exact current product cannot precede its named processing day.
        # This necessary condition does not establish when it was first published.
        processed = {
            key: scene
            for key, scene in in_usgs.items()
            if datetime.strptime(scene["id"].split("_")[4], "%Y%m%d").date() < date.date()
        }
        record["excluded_by_processing_day"] = [
            scene["id"] for key, scene in in_usgs.items() if key not in processed
        ]
        record["processed_before_cutoff"] = calculate(
            date,
            old,
            {key: pair for key, pair in official_arrays.items() if key in processed},
            processed,
            weights,
            predictor,
            selection,
        )
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cell", choices=PANEL, action="append", required=True)
    parser.add_argument("--period", choices=PERIODS, required=True)
    parser.add_argument("--reuse", type=Path, action="append", default=[])
    parser.add_argument("--local-only", action="store_true")
    args = parser.parse_args()
    retained_runs = [p.resolve() for p in args.reuse]
    for run in retained_runs:
        local.require(run.parent == REPORTS / "atlas_ndmi_panel_v1", "unexpected_reuse_path")
        local.require(load(run / "readback.json")["period"] == args.period, "reuse_period")
    out = (
        REPORTS
        / "atlas_ndmi_panel_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    inputs, input_hash = sample_inputs()
    geo_file = ROOT / "data/interim/grid_aoi_parts.geojson"
    features = {
        f["properties"]["grid_id"]: shape(f["geometry"]) for f in load(geo_file)["features"]
    }
    selection = load(ROOT / "configs/monthly_ndmi_assistant_selection_v1.json")
    local.require(
        selection["features"] == FEATURES
        and digest(ROOT / selection["model"]) == selection["model_sha256"],
        "frozen_model_identity",
    )
    raw_hashes = load(USGS_COPY_REPORT, USGS_COPY_SHA)["usgs_sha256"]
    model = XGBRegressor(n_jobs=4)
    model.load_model(ROOT / selection["model"])
    predictor = DecodedPredictor(model, selection["output_mode"])
    report = {
        "period": args.period,
        "archive_sha256": input_hash,
        "grid_sha256": digest(geo_file),
        "model_sha256": selection["model_sha256"],
        "uses_acquisition_time": True,
        "publication_time_verified": False,
        "production_admission": False,
        "local_only": args.local_only,
        "results": {},
    }
    for label in dict.fromkeys(args.cell):
        cell = PANEL[label]
        folder = out / cell
        folder.mkdir()
        try:
            result = run_period(
                cell,
                features[cell],
                args.period,
                folder,
                inputs,
                predictor,
                selection,
                raw_hashes,
                [p / cell for p in retained_runs],
                local_only=args.local_only,
            )
        except (local.PilotStop, ValueError) as exc:
            result = {"stop": str(exc)}
        report["results"][label] = {"grid_id": cell} | result
        save(out / "readback.json", report)
        print(
            label,
            {
                k: (v.get("mirror", {}).get("prediction"), v.get("missing_usgs_rasters"))
                for k, v in result.get("dates", {}).items()
            },
            result.get("stop"),
            flush=True,
        )


if __name__ == "__main__":
    main()
