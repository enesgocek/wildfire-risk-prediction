"""Compare the local Landsat reader with frozen November 2022 inputs."""

import argparse
import math
import re
import warnings
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import rasterio
import shapely
from affine import Affine
from pyproj import Transformer
from rasterio.errors import RasterioIOError
from shapely.ops import transform
from xgboost import XGBRegressor

from scripts.quality.run_landsat_spatial_compatibility import read_scene, safe_scenes, save
from scripts.web.serve_forest_planner import ROOT, build_planner, load
from wildfire_risk_prediction import landsat_local_pilot as local
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.landsat_transfer_guard import GuardedProcessProxy
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES

REFERENCE = datetime(2022, 11, 29, tzinfo=UTC)
CELLS = {
    "Antalya": "E6933_5K_V1_C594_R879",
    "Izmir": "E6933_5K_V1_C526_R902",
    "Mersin": "E6933_5K_V1_C652_R878",
    "Mugla": "E6933_5K_V1_C550_R879",
}
MIN_SUPPORT = 0.8


def historical_inputs():
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    base = ROOT / release["dataset_path"]
    manifest = load(base / "manifest.json", release["dataset_manifest_sha256"])
    path = base / "tuning.parquet"
    old_hash = manifest["artifacts"][path.name]["sha256"]
    if digest(path) != old_hash:
        raise ValueError("2022 archive identity mismatch")
    table = (
        pq.read_table(
            path,
            columns=["grid_id", *FEATURES],
            filters=[
                ("issue_cutoff_utc", "=", REFERENCE.isoformat()),
                ("grid_id", "in", list(CELLS.values())),
            ],
        )
        .to_pandas()
        .set_index("grid_id", verify_integrity=True)
    )
    local.require(set(table.index) == set(CELLS.values()), "historical_coverage")
    local.require(np.isfinite(table.to_numpy()).all(), "historical_values_nonfinite")
    return table, old_hash


def local_arrays(geo, scenes, http, folder):
    geom = transform(Transformer.from_crs(4326, 6933, always_xy=True).transform, geo)
    x0, y0, x1, y1 = geom.bounds
    left, top = math.floor(x0 / 30) * 30, math.ceil(y1 / 30) * 30
    affine = Affine(30, 0, left, 0, -30, top)
    rows, cols = np.indices((math.ceil((top - y0) / 30), math.ceil((x1 - left) / 30)))
    pixels = shapely.box(
        left + cols * 30, top - (rows + 1) * 30, left + (cols + 1) * 30, top - rows * 30
    )
    weights = shapely.area(shapely.intersection(pixels, geom))
    local.require(np.isclose(weights.sum(), geom.area, rtol=1e-9), "area_mismatch")
    assets = {href for scene in scenes for href in scene["assets"].values()}
    proxy = GuardedProcessProxy(http, sorted(assets))
    read_error = None
    try:
        with rasterio.Env(
            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            GDAL_HTTP_MAX_RETRY=0,
            GDAL_HTTP_TIMEOUT=20,
            CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
            VSI_CACHE="FALSE",
        ):
            arrays = [read_scene(scene, geo, affine, weights, proxy, folder) for scene in scenes]
    except RasterioIOError as exc:
        read_error = exc
    finally:
        proxy.close()
    if read_error:
        raise local.PilotStop(proxy.last_stop or "raster_read_failed") from read_error
    local.require(not proxy.last_stop, proxy.last_stop or "proxy_stop")
    return arrays, weights, geom.area


def compare_cell(geo, http, folder, original):
    since = REFERENCE - timedelta(days=60)
    query = urlencode(
        {
            "collections": "landsat-c2-l2",
            "bbox": ",".join(map(str, geo.bounds)),
            "datetime": f"{since:%Y-%m-%dT%H:%M:%SZ}/{REFERENCE:%Y-%m-%dT%H:%M:%SZ}",
            "limit": 100,
        }
    )
    scenes = safe_scenes(
        http.json(
            "https://planetarycomputer.microsoft.com/api/stac/v1/search?" + query,
            "2022_autumn_catalog",
        ),
        geo,
        REFERENCE,
    )
    local.require(
        len(scenes) <= 16 and all(re.fullmatch(r"[A-Za-z0-9_-]{8,100}", s["id"]) for s in scenes),
        "unexpected_catalog_size_or_id",
    )
    save(folder / "catalog.json", scenes)
    arrays, weights, area = local_arrays(geo, scenes, http, folder)
    compare, candidate = {}, original.copy()
    for days in (30, 60):
        selected = [
            pair
            for scene, pair in zip(scenes, arrays, strict=True)
            if datetime.fromisoformat(scene["datetime"]) >= REFERENCE - timedelta(days=days)
        ]
        record = {"scenes": len(selected), "support": 0.0}
        compare[str(days)] = record
        if not selected:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            ndvi, ndmi = np.nanmedian(np.stack(selected), axis=0)
        mask = np.isfinite(ndvi) & np.isfinite(ndmi)
        support = float(np.sum(weights[mask]))
        record["support"] = support / area
        if support > 0:
            for key, values in (("ndvi", ndvi), ("ndmi", ndmi)):
                feature = f"vegetation_{days}d_{key}"
                value = float(np.sum(weights[mask] * values[mask]) / support)
                record[key] = {
                    "local": value,
                    "old": float(original[feature]),
                    "difference": value - float(original[feature]),
                }
                candidate[feature] = value
    if not all(row["support"] >= MIN_SUPPORT for row in compare.values()):
        candidate = None
    return compare, candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--province", choices=CELLS)
    args = parser.parse_args()
    if not args.run:
        return
    stamp = datetime.now(UTC)
    out = (
        ROOT
        / "outputs/reports/dataset/atlas_autumn_ndmi_v1"
        / (stamp.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    table, old_hash = historical_inputs()
    planner, _ = build_planner()
    selection = load(ROOT / "configs/monthly_ndmi_assistant_selection_v1.json")
    local.require(
        selection["features"] == FEATURES
        and digest(ROOT / selection["model"]) == selection["model_sha256"],
        "model_identity",
    )
    model = XGBRegressor(n_jobs=4)
    model.load_model(ROOT / selection["model"])
    predictor = DecodedPredictor(model, selection["output_mode"])
    http = local.BudgetHTTP(
        {
            "original_probe_start_utc": stamp.isoformat(),
            "max_body_bytes": 96 * 1024**2,
            "max_requests": 1200,
            "max_seconds": 420,
            "prior_probe_body_bytes": 0,
            "prior_probe_request_attempts": 0,
        },
        out,
    )
    results = {}
    provinces = [args.province] if args.province else list(CELLS)
    for province in provinces:
        cell = CELLS[province]
        folder = out / cell
        folder.mkdir()
        try:
            http.check()
            geo = planner.locations.geometries[planner.locations.ids.index(cell)]
            original = table.loc[cell, FEATURES]
            changes, candidate = compare_cell(geo, http, folder, original)
            record = {"cell": cell, "windows": changes, "prediction_delta_ndmi": None}
            if candidate is not None:
                before, after = predictor.predict(
                    pd.DataFrame([original, candidate], columns=FEATURES),
                    iteration_range=(0, selection["tree_count"]),
                )
                record["prediction_delta_ndmi"] = float(after - before)
            results[province] = record
            print(province, "complete", record["prediction_delta_ndmi"], flush=True)
        except (local.PilotStop, RasterioIOError) as exc:
            reason = str(exc) if isinstance(exc, local.PilotStop) else "raster_read_failed"
            results[province] = {"cell": cell, "stop": reason}
            print(province, reason, flush=True)
            break
        finally:
            save(
                out / "readback.json",
                {
                    "reference_utc": REFERENCE.isoformat(),
                    "tuning_parquet_sha256": old_hash,
                    "model_sha256": selection["model_sha256"],
                    "results": results,
                    "http_requests": http.requests,
                    "http_bytes": http.bytes,
                    "production_admission": False,
                },
            )


if __name__ == "__main__":
    main()
