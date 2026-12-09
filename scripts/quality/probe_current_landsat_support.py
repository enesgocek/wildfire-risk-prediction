"""One retained Muğla AOI, two recent windows; bounded local diagnostic only."""

import argparse
import importlib.util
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
import shapely
from affine import Affine
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

from wildfire_risk_prediction import landsat_local_pilot as local
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.landsat_transfer_guard import GuardedProcessProxy

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset/current_landsat_support_v1"
GRID = "E6933_5K_V1_C546_R883"
FROZEN = ROOT / "scripts/quality/run_landsat_spatial_compatibility.py"


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def worker(output):
    plan = json.loads((output / "execution.json").read_bytes())
    for name, expected in plan["input_hashes"].items():
        local.require(digest(ROOT / name) == expected, "input_identity")
    module_spec = importlib.util.spec_from_file_location("frozen_spatial_diagnostic", FROZEN)
    frozen = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(frozen)
    geometry = [
        item
        for item in json.loads((ROOT / "data/interim/grid_aoi_parts.geojson").read_bytes())[
            "features"
        ]
        if item["properties"]["grid_id"] == GRID
    ]
    local.require(len(geometry) == 1, "unique_AOI_required")
    geo = shape(geometry[0]["geometry"])
    projected = transform(Transformer.from_crs(4326, 6933, always_xy=True).transform, geo)
    x0, y0, x1, y1 = projected.bounds
    left, top = math.floor(x0 / 30) * 30, math.ceil(y1 / 30) * 30
    width, height = math.ceil((x1 - left) / 30), math.ceil((top - y0) / 30)
    affine = Affine(30, 0, left, 0, -30, top)
    rows, cols = np.indices((height, width))
    pixels = shapely.box(
        left + cols * 30, top - (rows + 1) * 30, left + (cols + 1) * 30, top - rows * 30
    )
    weights = shapely.area(shapely.intersection(pixels, projected))
    local.require(np.isclose(weights.sum(), projected.area, rtol=1e-9), "AOI_weight_area")
    np.savez_compressed(output / "weights.npz", area_m2=weights)
    save(
        output / "grid.json",
        {
            "grid_id": GRID,
            "affine": list(affine)[:6],
            "shape": list(weights.shape),
            "AOI_area_m2": projected.area,
        },
    )
    http, proxy = local.BudgetHTTP(plan, output), None
    target = datetime(2026, 11, 29, tzinfo=UTC)
    scenes, summaries, completed, stop = [], [], [], None
    try:
        query = {
            "collections": "landsat-c2-l2",
            "bbox": ",".join(map(str, geo.bounds)),
            "datetime": "2026-09-30T00:00:00Z/2026-11-29T00:00:00Z",
            "limit": 100,
        }
        response = http.json(
            "https://planetarycomputer.microsoft.com/api/stac/v1/search?" + urlencode(query),
            "complete_60d_catalog",
        )
        scenes = frozen.safe_scenes(response, geo, target)
        local.require(len(scenes) <= 20, "scene_limit")
        save(output / "catalog.json", scenes)
        proxy = GuardedProcessProxy(
            http, [href for scene in scenes for href in scene["assets"].values()]
        )
        arrays = {}
        with rasterio.Env(
            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            GDAL_HTTP_MAX_RETRY=0,
            GDAL_HTTP_TIMEOUT=20,
            CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
            VSI_CACHE="FALSE",
        ):
            for scene in scenes:
                http.check_time_only()
                arrays[scene["id"]] = frozen.read_scene(scene, geo, affine, weights, proxy, output)
                completed.append(scene["id"])
                print("Completed", scene["id"], flush=True)
        for days in (30, 60):
            chosen = [
                s
                for s in scenes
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
            summaries.append(
                {
                    "window_days": days,
                    "scene_count": len(chosen),
                    "valid_area_m2": support,
                    "support_to_AOI_ratio": support / projected.area,
                    "NDVI": float((medians[0][valid] * weights[valid]).sum() / support)
                    if support
                    else None,
                    "NDMI": float((medians[1][valid] * weights[valid]).sum() / support)
                    if support
                    else None,
                    "latest_batch_acquisition_utc": max(s["datetime"] for s in chosen),
                    "local_candidate_support_ge_0p8": support / projected.area >= 0.8,
                    "feature_admission": False,
                }
            )
    except Exception as exc:
        stop = str(exc) if isinstance(exc, local.PilotStop) else type(exc).__name__
    finally:
        if proxy:
            proxy.close()
            stop = stop or proxy.last_stop
        for name, expected in plan["input_hashes"].items():
            local.require(digest(ROOT / name) == expected, "input_closure")
        save(
            output / "readback.json",
            {
                "status": "two_local_window_diagnostics_complete_not_equivalence"
                if stop is None and len(summaries) == 2
                else "stopped_partial_not_admitted",
                "stop_code": stop,
                "grid_id": GRID,
                "reference_cutoff_utc": target.isoformat(),
                "completed_scene_ids": completed,
                "catalog_scene_count": len(scenes),
                "summaries": summaries,
                "body_bytes": http.bytes,
                "HTTP_attempts": http.requests,
                "elapsed_seconds": (datetime.now(UTC) - http.start).total_seconds(),
                "input_hashes": plan["input_hashes"],
                "artifact_hashes": {
                    p.name: digest(p)
                    for p in output.iterdir()
                    if p.is_file() and p.name not in ("readback.json", "child.log")
                },
                "local_reprojection_method_equivalence_accepted": False,
                "model_executed": False,
                "production_admission": False,
                "2025_requested": False,
            },
        )
        print("Done", stop or "two_diagnostic_windows", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--worker", type=Path)
    args = parser.parse_args()
    if args.worker:
        output = args.worker.resolve()
        local.require(output.is_relative_to(BASE), "output_scope")
        worker(output)
        return
    if not args.run:
        print("No network or data access. Use --run for one AOI, 60 days, 20-scene maximum.")
        return
    output = BASE / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    output.mkdir(parents=True, exist_ok=False)
    sources = [
        Path(__file__),
        FROZEN,
        Path(local.__file__),
        ROOT / "src/wildfire_risk_prediction/landsat_transfer_guard.py",
        ROOT / "data/interim/grid_aoi_parts.geojson",
    ]
    save(
        output / "execution.json",
        {
            "purpose": "current_input_availability_and_support_diagnostic_only",
            "authorization": "user_continue_2026_12_09_same_product_source_preparation",
            "original_probe_start_utc": datetime.now(UTC).isoformat(),
            "max_seconds": 900,
            "max_body_bytes": 67108864,
            "max_requests": 384,
            "prior_probe_body_bytes": 0,
            "prior_probe_request_attempts": 0,
            "maximum_scenes": 20,
            "input_hashes": {p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
            "paid_compute_or_new_training": False,
        },
    )
    print(output.relative_to(ROOT), flush=True)
    with (output / "child.log").open("w", encoding="utf-8") as log:
        try:
            child = subprocess.run(
                [sys.executable, str(Path(__file__)), "--worker", str(output)],
                cwd=ROOT,
                stdout=log,
                stderr=log,
                timeout=920,
                check=False,
            )
            result = {"status": "child_exited", "returncode": child.returncode}
        except subprocess.TimeoutExpired:
            result = {"status": "hard_deadline_partial_outputs_retained"}
    result["child_log_sha256"] = digest(output / "child.log")
    save(output / "launcher_receipt.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    main()
