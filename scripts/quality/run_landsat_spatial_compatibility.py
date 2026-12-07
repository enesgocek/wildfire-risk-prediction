"""Bounded four-cell 2022 diagnostic; never accepted feature production."""

import csv
import json
import math
import subprocess
import sys
import warnings
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from uuid import uuid4

import numpy as np
import rasterio
from affine import Affine
from pyproj import Transformer
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds
from shapely.geometry import box, shape
from shapely.ops import transform

from wildfire_risk_prediction import landsat_local_pilot as local
from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
PROPOSAL = BASE / (
    "landsat_spatial_compatibility_preparation_v1/20261125T093449Z_263452e2/proposal.json"
)
EXPECTED = "7d191d1c49ae6c6b353fe2819cda40963591ee42f3107ea40269896b7dc363a7"
ASSETS = ("red", "nir08", "swir16", "qa_pixel", "qa_radsat")


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def safe_scenes(response, geo, target):
    """Require a complete page and preserve only eligible, unsigned scientific metadata."""
    local.require(
        not any(x.get("rel") == "next" for x in response.get("links", [])),
        "incomplete_catalog_page",
    )
    records = []
    for scene in response["features"]:
        props = scene["properties"]
        if props.get("platform") != "landsat-8" or props.get("landsat:collection_category") != "T1":
            continue
        stamp = datetime.fromisoformat(props["datetime"].replace("Z", "+00:00"))
        if not target - timedelta(days=60) <= stamp < target:
            continue
        if not shape(scene["geometry"]).intersects(geo):
            continue
        local.require(scene["collection"] == "landsat-c2-l2", "unexpected_collection")
        records.append(
            {
                "id": scene["id"],
                "datetime": stamp.isoformat(),
                "assets": {key: local.unsigned(scene["assets"][key]["href"]) for key in ASSETS},
                "processing_metadata": {
                    key: props.get(key)
                    for key in ("created", "updated", "landsat:scene_id", "landsat:product_id")
                },
            }
        )
    local.require(
        records and len({s["id"] for s in records}) == len(records), "empty_or_duplicate_catalog"
    )
    return sorted(records, key=lambda s: (s["datetime"], s["id"]))


def read_scene(scene, geo, affine, weights, proxy, folder):
    native, window, source_crs, source_transform = {}, None, None, None
    for key in ASSETS:
        with rasterio.open(proxy.url(scene["assets"][key])) as source:
            local.require(source.count == 1 and source.crs is not None, "band_georeference")
            if window is None:
                bounds = transform_bounds(4326, source.crs, *geo.bounds, densify_pts=21)
                tentative = from_bounds(*bounds, transform=source.transform)
                c0, r0 = (
                    max(0, math.floor(tentative.col_off) - 2),
                    max(0, math.floor(tentative.row_off) - 2),
                )
                c1 = min(source.width, math.ceil(tentative.col_off + tentative.width) + 2)
                r1 = min(source.height, math.ceil(tentative.row_off + tentative.height) + 2)
                local.require(c1 > c0 and r1 > r0, "empty_native_window")
                window = Window(c0, r0, c1 - c0, r1 - r0)
                source_crs, source_transform = source.crs, source.window_transform(window)
            local.require(
                source.crs == source_crs and source.window_transform(window) == source_transform,
                "native_band_grid_mismatch",
            )
            native[key] = source.read(1, window=window, masked=False)
    pair = local.native_indices(*(native[key] for key in ASSETS))
    arrays = []
    for index in pair:
        dest = np.full(weights.shape, np.nan)
        reproject(
            index,
            dest,
            src_transform=source_transform,
            src_crs=source_crs,
            src_nodata=np.nan,
            dst_transform=affine,
            dst_crs="EPSG:6933",
            dst_nodata=np.nan,
            resampling=Resampling.nearest,
        )
        arrays.append(dest)
    np.savez_compressed(folder / (scene["id"] + ".npz"), ndvi=arrays[0], ndmi=arrays[1])
    return arrays


def work(out):
    decision = json.loads((out / "execution.json").read_bytes())
    local.require(digest(PROPOSAL) == EXPECTED, "proposal_identity")
    proposal = json.loads(PROPOSAL.read_bytes())
    local.require(
        digest(Path(local.__file__))
        == "db0de698c22856ba3b9256ca6f8151e3488064c0976a699f1839159d23755dfd",
        "unchanged_transfer_math_module",
    )
    pins = {
        p: digest(p)
        for p in (PROPOSAL, Path(__file__), Path(local.__file__), out / "execution.json")
    }
    for name, expected in proposal["reference_input_sha256"].items():
        local.require(digest(ROOT / name) == expected, "reference_identity")
        pins[ROOT / name] = expected
    geometry_path = ROOT / "data/interim/grid_aoi_parts.geojson"
    features = {
        f["properties"]["grid_id"]: shape(f["geometry"])
        for f in json.loads(geometry_path.read_bytes())["features"]
    }
    reference_path = ROOT / "data/interim/vegetation/full_grid_v1/2022-07-01_b64/snapshots.csv"
    with reference_path.open(encoding="utf-8-sig", newline="") as file:
        reference = {(r["grid_id"], int(r["window_days"])): r for r in csv.DictReader(file)}
    http = local.BudgetHTTP(decision, out)
    proxy, summaries, catalogs = None, [], {}
    status, stop = "incomplete", None
    try:
        target = datetime(2022, 7, 1, tzinfo=UTC)
        for sample in proposal["samples"]:
            grid = sample["grid_id"]
            params = {
                "collections": "landsat-c2-l2",
                "bbox": ",".join(map(str, features[grid].bounds)),
                "datetime": "2022-05-02T00:00:00Z/2022-07-01T00:00:00Z",
                "limit": 100,
            }
            raw = http.json(
                "https://planetarycomputer.microsoft.com/api/stac/v1/search?" + urlencode(params),
                "bounded_2022_catalog",
            )
            catalogs[grid] = safe_scenes(raw, features[grid], target)
        all_scenes = {s["id"]: s for rows in catalogs.values() for s in rows}
        local.require(len(all_scenes) <= 40, "unique_scene_limit")
        save(out / "public_catalogs.json", catalogs)
        proxy = local.ProcessProxy(
            http, list({href for scene in all_scenes.values() for href in scene["assets"].values()})
        )
        for sample in proposal["samples"]:
            http.check_time_only()
            grid, province = sample["grid_id"], sample["province"]
            folder = out / grid
            folder.mkdir()
            geo = features[grid]
            projected = transform(Transformer.from_crs(4326, 6933, always_xy=True).transform, geo)
            x0, y0, x1, y1 = projected.bounds
            left, top = math.floor(x0 / 30) * 30, math.ceil(y1 / 30) * 30
            width, height = math.ceil((x1 - left) / 30), math.ceil((top - y0) / 30)
            affine = Affine(30, 0, left, 0, -30, top)
            weights = np.array(
                [
                    [
                        projected.intersection(
                            box(
                                left + c * 30, top - (r + 1) * 30, left + (c + 1) * 30, top - r * 30
                            )
                        ).area
                        for c in range(width)
                    ]
                    for r in range(height)
                ]
            )
            np.savez_compressed(folder / "weights.npz", area_m2=weights)
            save(
                folder / "grid.json",
                {
                    "affine": list(affine)[:6],
                    "AOI_area_m2": projected.area,
                    "crs": "EPSG:6933",
                    "shape": list(weights.shape),
                },
            )
            arrays = {}
            with rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_HTTP_TIMEOUT=20,
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                VSI_CACHE="FALSE",
            ):
                for scene in catalogs[grid]:
                    http.check_time_only()
                    arrays[scene["id"]] = read_scene(scene, geo, affine, weights, proxy, folder)
                    print("Scene completed", province, scene["id"], flush=True)
            for days in (30, 60):
                chosen = [
                    s
                    for s in catalogs[grid]
                    if datetime.fromisoformat(s["datetime"]) >= target - timedelta(days=days)
                ]
                local.require(chosen, "no_scene_in_window")
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    medians = [
                        np.nanmedian(np.stack([arrays[s["id"]][i] for s in chosen]), axis=0)
                        for i in range(2)
                    ]
                valid = np.isfinite(medians[0]) & np.isfinite(medians[1])
                support = float(weights[valid].sum())
                old = reference[(grid, days)]
                row = {
                    "grid_id": grid,
                    "province": province,
                    "window_days": days,
                    "scenes": len(chosen),
                    "local_support_m2": support,
                    "old_support_m2": float(old["valid_area_m2"]),
                    "feature_admitted": False,
                }
                for i, field in enumerate(("ndvi", "ndmi")):
                    value = (
                        float((medians[i][valid] * weights[valid]).sum() / support)
                        if support
                        else None
                    )
                    row["local_" + field] = value
                    row["old_" + field] = float(old[field + "_median_mean"])
                    row[field + "_local_minus_old"] = (
                        value - row["old_" + field] if value is not None else None
                    )
                summaries.append(row)
                save(out / "summaries.json", summaries)
    except Exception as exc:
        stop = str(exc) if isinstance(exc, local.PilotStop) else type(exc).__name__
    finally:
        if proxy:
            proxy.close()
        local.require(all(digest(p) == h for p, h in pins.items()), "input_closure")
        if stop is None and len(summaries) == 8:
            status = "eight_diagnostic_summaries_complete_equivalence_not_accepted"
        else:
            status = "stopped_partial_outputs_retained_no_feature_admission"
        save(
            out / "readback.json",
            {
                "status": status,
                "stop_code": stop,
                "analysis_date": "2026-12-07",
                "elapsed_seconds": (datetime.now(UTC) - http.start).total_seconds(),
                "body_bytes": http.bytes,
                "HTTP_attempts": http.requests,
                "summary_count": len(summaries),
                "catalog_cells": len(catalogs),
                "feature_or_label_admission_model_prediction_final_merge": False,
                "input_sha256": {p.relative_to(ROOT).as_posix(): h for p, h in pins.items()},
                "artifact_sha256": {
                    p.relative_to(out).as_posix(): digest(p)
                    for p in out.rglob("*")
                    if p.is_file() and p.name not in ("readback.json", "child.log")
                },
            },
        )
        print(status, stop or "", flush=True)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        out = Path(sys.argv[2]).resolve()
        local.require(out.is_relative_to(BASE / "landsat_spatial_compatibility_v1"), "output_scope")
        work(out)
        return
    local.require(len(sys.argv) == 1, "unexpected_arguments")
    out = (
        BASE
        / "landsat_spatial_compatibility_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    save(
        out / "execution.json",
        {
            "decision_date": "2026-12-07",
            "decision_source": (
                "user_resume_accelerate_dataset_work_after_concrete_four_cell_proposal"
            ),
            "explicit_A_letter_received": False,
            "proposal_sha256": EXPECTED,
            "original_probe_start_utc": datetime.now(UTC).isoformat(),
            "prior_probe_body_bytes": 0,
            "prior_probe_request_attempts": 0,
            "max_seconds": 900,
            "max_body_bytes": 268435456,
            "max_requests": 2048,
        },
    )
    print(out.relative_to(ROOT).as_posix(), flush=True)
    with (out / "child.log").open("w", encoding="utf-8") as log:
        try:
            child = subprocess.run(
                [sys.executable, str(Path(__file__)), "--worker", str(out)],
                cwd=ROOT,
                stdout=log,
                stderr=log,
                timeout=900,
                check=False,
            )
            result = {"status": "child_exited", "returncode": child.returncode}
        except subprocess.TimeoutExpired:
            result = {"status": "900_second_deadline_outputs_retained"}
    result["closed_child_log_sha256"] = digest(out / "child.log")
    save(out / "launcher_receipt.json", result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
