"""Recheck the November 2022 İzmir sample with the two exact USGS products."""

import argparse
import math
import warnings
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import rasterio
import shapely
from affine import Affine
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
from xgboost import XGBRegressor

from scripts.quality.audit_atlas_autumn_ndmi import CELLS, MIN_SUPPORT, REFERENCE, historical_inputs
from scripts.quality.inspect_manual_landsat_recovery import read_mtl
from scripts.quality.run_landsat_spatial_compatibility import read_scene, save
from scripts.web.serve_forest_planner import ROOT, build_planner, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_candidate_assessment import DecodedPredictor
from wildfire_risk_prediction.monthly_ndmi_inference import FEATURES

GRID = CELLS["Izmir"]
INBOX = ROOT / "data/raw/external/landsat_izmir_nov2022"
STAC = ROOT / "outputs/cache/atlas_izmir_usgs"
BASE = ROOT / "outputs/reports/dataset/atlas_autumn_ndmi_v1/20261209T230137Z_17c0c67f"
BASE_SHA = "91388301fb206e145739a1e4900b41f1f41dd535c2018331a1edbdeefd6de079"
PRODUCTS = {
    "LC08_L2SP_181033_20221103_20221114_02_T1": (
        33,
        "0762e317a8aace5d2f5db52aca0e5b078da3a8bde4e24f734b621298420fbe86",
    ),
    "LC08_L2SP_181034_20221103_20221114_02_T1": (
        34,
        "4372a8f13d469e11af95f37e09c5c80e6c0f8d78d331cedf88585d86663e2e38",
    ),
}
BANDS = {
    "red": ("SR_B4.TIF", "FILE_NAME_BAND_4"),
    "nir08": ("SR_B5.TIF", "FILE_NAME_BAND_5"),
    "swir16": ("SR_B6.TIF", "FILE_NAME_BAND_6"),
    "qa_pixel": ("QA_PIXEL.TIF", "FILE_NAME_QUALITY_L1_PIXEL"),
    "qa_radsat": ("QA_RADSAT.TIF", "FILE_NAME_QUALITY_L1_RADIOMETRIC_SATURATION"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expected_paths(product, downloads):
    suffixes = [suffix for suffix, _ in BANDS.values()] + ["MTL.txt"]
    paths = {}
    for suffix in suffixes:
        name = f"{product}_{suffix}"
        candidates = (INBOX / name, INBOX / product / name, downloads / name)
        paths[suffix] = next((path for path in candidates if path.is_file()), candidates[0])
    return paths


def checked_scene(paths, product, row, stac_hash, geo):
    item = load(STAC / f"{product}_STAC.json", stac_hash)
    require(product.split("_")[2] == f"181{row:03d}", "Unexpected İzmir product row")
    return validate_local_product(paths, item, product, geo)


def validate_local_product(paths, item, product, geo, *, require_full_footprint=True):
    footprint = shape(item["geometry"])
    require(
        item["id"] == product + "_SR"
        and (footprint.covers(geo) if require_full_footprint else footprint.intersects(geo)),
        "USGS scene footprint or ID mismatch",
    )
    _, level, wrs, acquired, _, _, _ = product.split("_")
    metadata = paths["MTL.txt"]
    require(0 < metadata.stat().st_size < 200_000, "MTL size")
    groups = read_mtl(metadata)
    contents = groups["PRODUCT_CONTENTS"]
    attrs = groups["IMAGE_ATTRIBUTES"]
    projection = groups["PROJECTION_ATTRIBUTES"]
    scale = groups["LEVEL2_SURFACE_REFLECTANCE_PARAMETERS"]
    require(
        contents["LANDSAT_PRODUCT_ID"] == product
        and contents["PROCESSING_LEVEL"] == level
        and attrs["SPACECRAFT_ID"] == "LANDSAT_8"
        and attrs["DATE_ACQUIRED"] == datetime.strptime(acquired, "%Y%m%d").date().isoformat()
        and (int(attrs["WRS_PATH"]), int(attrs["WRS_ROW"])) == (int(wrs[:3]), int(wrs[3:]))
        and projection["MAP_PROJECTION"] == "UTM"
        and projection["DATUM"] == "WGS84",
        "MTL acquisition, product or projection mismatch",
    )
    require(
        all(
            float(scale[f"REFLECTANCE_MULT_BAND_{i}"]) == 0.0000275
            and float(scale[f"REFLECTANCE_ADD_BAND_{i}"]) == -0.2
            for i in (4, 5, 6)
        ),
        "MTL reflectance scale mismatch",
    )
    assets, expected_grid = {}, None
    for key, (suffix, field) in BANDS.items():
        path = paths[suffix]
        require(
            contents[field] == path.name == Path(item["assets"][key]["href"]).name,
            f"USGS filename mismatch for {suffix}",
        )
        with path.open("rb") as file:
            require(
                file.read(4) in (b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"),
                f"TIFF signature for {suffix}",
            )
        with rasterio.open(path) as band:
            require(
                band.driver == "GTiff"
                and band.count == 1
                and band.dtypes == ("uint16",)
                and band.res == (30, 30)
                and band.crs is not None
                and band.crs.to_epsg() == 32600 + int(projection["UTM_ZONE"])
                and band.width == int(projection["REFLECTIVE_SAMPLES"])
                and band.height == int(projection["REFLECTIVE_LINES"]),
                f"TIFF profile mismatch for {suffix}",
            )
            grid = (band.crs, band.transform, band.width, band.height)
            require(
                expected_grid is None or grid == expected_grid, f"Band grid mismatch for {suffix}"
            )
            expected_grid = grid
            for corner, r, c in (
                ("UL", 0, 0),
                ("UR", 0, band.width - 1),
                ("LL", band.height - 1, 0),
                ("LR", band.height - 1, band.width - 1),
            ):
                x, y = band.xy(r, c)
                require(
                    abs(x - float(projection[f"CORNER_{corner}_PROJECTION_X_PRODUCT"])) < 1e-6
                    and abs(y - float(projection[f"CORNER_{corner}_PROJECTION_Y_PRODUCT"])) < 1e-6,
                    f"MTL corner mismatch for {suffix}",
                )
        assets[key] = str(path)
    return {
        "id": product,
        "datetime": datetime.fromisoformat(item["properties"]["datetime"]).isoformat(),
        "assets": assets,
    }


class LocalRasters:
    def url(self, path):
        return path


def grid_for(geo):
    area = transform(Transformer.from_crs(4326, 6933, always_xy=True).transform, geo)
    x0, y0, x1, y1 = area.bounds
    left, top = math.floor(x0 / 30) * 30, math.ceil(y1 / 30) * 30
    rows, cols = np.indices((math.ceil((top - y0) / 30), math.ceil((x1 - left) / 30)))
    pixels = shapely.box(
        left + cols * 30, top - (rows + 1) * 30, left + (cols + 1) * 30, top - rows * 30
    )
    weights = shapely.area(shapely.intersection(pixels, area))
    require(np.isclose(weights.sum(), area.area, rtol=1e-9), "Area partition differs")
    return Affine(30, 0, left, 0, -30, top), weights


def summarize(dated_arrays, weights, original, *, reference=REFERENCE):
    rows, candidate = {}, original.copy()
    for days in (30, 60):
        cutoff = reference - timedelta(days=days)
        arrays = [pair for date, pair in dated_arrays if cutoff <= date < reference]
        require(bool(arrays), "Empty comparison window")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            medians = np.nanmedian(np.stack(arrays), axis=0)
        valid = np.isfinite(medians).all(axis=0)
        support = float(weights[valid].sum())
        ratio = support / float(weights.sum())
        row = {"scenes": len(arrays), "support": ratio}
        for name, values in zip(("ndvi", "ndmi"), medians, strict=True):
            feature = f"vegetation_{days}d_{name}"
            value = float(np.sum(values[valid] * weights[valid]) / support) if support else None
            candidate[feature] = value
            row[name] = value
        rows[str(days)] = row
    return rows, candidate if min(r["support"] for r in rows.values()) >= MIN_SUPPORT else None


def baseline(weights, original):
    reference = load(BASE / "readback.json", BASE_SHA)["results"]["Izmir"]
    folder = BASE / GRID
    pins, arrays = {}, []
    for scene in load(folder / "catalog.json"):
        path = folder / (scene["id"] + ".npz")
        pins[path.name] = digest(path)
        with np.load(path, allow_pickle=False) as file:
            pair = [file["ndvi"], file["ndmi"]]
        require(all(a.shape == weights.shape for a in pair), "Retained array shape mismatch")
        arrays.append((datetime.fromisoformat(scene["datetime"]), pair))
    summary, _ = summarize(arrays, weights, original)
    for days, row in summary.items():
        known = reference["windows"][days]
        require(
            row["scenes"] == known["scenes"] and abs(row["support"] - known["support"]) < 1e-10,
            "Baseline support mismatch",
        )
        for key in ("ndvi", "ndmi"):
            require(
                math.isclose(row[key], known[key]["local"], abs_tol=1e-12)
                and math.isclose(
                    original[f"vegetation_{days}d_{key}"], known[key]["old"], abs_tol=1e-12
                ),
                "Baseline NDVI/NDMI mismatch",
            )
    return arrays, pins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--downloads", type=Path, default=Path.home() / "Downloads")
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    planner, _ = build_planner()
    geo = planner.locations.geometries[planner.locations.ids.index(GRID)]
    affine, weights = grid_for(geo)
    reference, reference_hash = historical_inputs()
    original = reference.loc[GRID, FEATURES]
    cached, array_hashes = baseline(weights, original)
    print(f"Baseline reproduced from {len(cached)} cached scenes.")
    paths = {product: expected_paths(product, args.downloads) for product in PRODUCTS}
    missing = [
        path.name for files in paths.values() for path in files.values() if not path.is_file()
    ]
    for name in missing:
        print("Missing", name)
    if missing or not args.run:
        print(f"Ready files: {12 - len(missing)}/12")
        return
    out = (
        ROOT
        / "outputs/reports/dataset/atlas_izmir_usgs_adjustment_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    new_arrays, source_hashes = [], {}
    for product, (row, stac_hash) in PRODUCTS.items():
        files = paths[product]
        before = {path.name: digest(path) for path in files.values()}
        scene = checked_scene(files, product, row, stac_hash, geo)
        pair = read_scene(scene, geo, affine, weights, LocalRasters(), out)
        require(
            before == {path.name: digest(path) for path in files.values()},
            "Input file changed during processing",
        )
        source_hashes.update(before)
        new_arrays.append((datetime.fromisoformat(scene["datetime"]), pair))
    selection = load(ROOT / "configs/monthly_ndmi_assistant_selection_v1.json")
    require(
        selection["features"] == FEATURES
        and digest(ROOT / selection["model"]) == selection["model_sha256"],
        "Frozen model identity mismatch",
    )
    model = XGBRegressor(n_jobs=4)
    model.load_model(ROOT / selection["model"])
    predictor = DecodedPredictor(model, selection["output_mode"])
    row_sets = (cached, cached + new_arrays[:1], cached + new_arrays[1:], cached + new_arrays)
    names = ("mirror_only", "add_181033", "add_181034", "add_both_usgs")
    results = {}
    for name, array_list in zip(names, row_sets, strict=True):
        windows, alternative = summarize(array_list, weights, original)
        shifts = None
        if alternative is not None:
            before, after = predictor.predict(
                pd.DataFrame([original, alternative], columns=FEATURES),
                iteration_range=(0, selection["tree_count"]),
            )
            shifts = {
                "archive_input_ndmi": float(before),
                "variant_input_ndmi": float(after),
                "difference_ndmi": float(after - before),
            }
        results[name] = {"windows": windows, "prediction": shifts}
    save(
        out / "readback.json",
        {
            "reference": REFERENCE.isoformat(),
            "grid_id": GRID,
            "frozen_input_sha256": reference_hash,
            "frozen_model_sha256": selection["model_sha256"],
            "baseline_array_sha256": array_hashes,
            "usgs_sha256": source_hashes,
            "results": results,
            "production_admission": False,
        },
    )
    print(out.relative_to(ROOT))
    print([(name, data["prediction"]) for name, data in results.items()])


if __name__ == "__main__":
    main()
