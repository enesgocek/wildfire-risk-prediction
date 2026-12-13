"""Validate and retain the one user-downloaded SR_B5 band; never fetch remote data."""

import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.io import MemoryFile
from shapely.geometry import box, shape
from shapely.ops import transform

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
PRODUCT = "LC08_L2SP_176034_20220609_20220616_02_T1"
SCENE = "LC08_L2SP_176034_20220609_02_T1"
GRID = "E6933_5K_V1_C652_R878"
DEST = ROOT / "data/raw/external/landsat_manual_recovery_v1" / PRODUCT
OLD = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_mtl(path):
    """Preserve group context: the same file also contains different Level-1 fields."""
    stack, groups = [], {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        key, value = [v.strip() for v in line.split("=", 1)]
        value = value.strip('"')
        if key == "GROUP":
            stack.append(value)
            require(tuple(stack) not in groups, "Repeated MTL group")
            groups[tuple(stack)] = {}
        elif key == "END_GROUP":
            require(stack and stack[-1] == value, "Unbalanced MTL groups")
            stack.pop()
        else:
            require(stack and key not in groups[tuple(stack)], "Duplicate MTL field")
            groups[tuple(stack)][key] = value
    require(not stack, "Unclosed MTL group")
    return {key[-1]: value for key, value in groups.items()}


def main():
    dest = DEST / (PRODUCT + "_SR_B5.TIF")
    download = Path.home() / "Downloads" / dest.name
    source = dest if dest.is_file() else download
    mtl = DEST / (PRODUCT + "_MTL.txt")
    require(source.is_file() and mtl.is_file(), "Both manual files required")
    source_sha, mtl_sha = digest(source), digest(mtl)
    require(
        mtl_sha == "91365e77e095f9c57c2b77ee162a237cc775bdcf8c1a03b0254c5404642e0b56",
        "Previously inspected MTL identity",
    )
    groups = read_mtl(mtl)
    product, attrs, projection, scale = [
        groups[key]
        for key in (
            "PRODUCT_CONTENTS",
            "IMAGE_ATTRIBUTES",
            "PROJECTION_ATTRIBUTES",
            "LEVEL2_SURFACE_REFLECTANCE_PARAMETERS",
        )
    ]
    require(
        product["LANDSAT_PRODUCT_ID"] == PRODUCT
        and product["PROCESSING_LEVEL"] == "L2SP"
        and product["FILE_NAME_BAND_5"] == source.name,
        "Level-2 product and band identity",
    )
    require(
        attrs["DATE_ACQUIRED"] == "2022-06-09"
        and attrs["SPACECRAFT_ID"] == "LANDSAT_8"
        and int(attrs["WRS_PATH"]) == 176
        and int(attrs["WRS_ROW"]) == 34,
        "Acquisition identity",
    )
    require(
        float(scale["REFLECTANCE_MULT_BAND_5"]) == 0.0000275
        and float(scale["REFLECTANCE_ADD_BAND_5"]) == -0.2,
        "Same Level-2 scaling",
    )
    prior = json.loads((OLD / "readback.json").read_bytes())
    catalog = OLD / "public_catalogs.json"
    require(digest(catalog) == prior["artifact_sha256"][catalog.name], "Frozen catalog identity")
    scene = next(s for s in json.loads(catalog.read_bytes())[GRID] if s["id"] == SCENE)
    red_key = hashlib.sha256(scene["assets"]["red"].encode()).hexdigest()[:20]
    red_header = OLD / f"range_{red_key}_0_16383.bin"
    require(digest(red_header) == prior["artifact_sha256"][red_header.name], "Retained red header")
    geometry_path = ROOT / "data/interim/grid_aoi_parts.geojson"
    require(
        digest(geometry_path) == prior["input_sha256"][geometry_path.relative_to(ROOT).as_posix()],
        "Frozen AOI identity",
    )
    geo = next(
        shape(f["geometry"])
        for f in json.loads(geometry_path.read_bytes())["features"]
        if f["properties"]["grid_id"] == GRID
    )
    with source.open("rb") as file:
        require(file.read(4) in (b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"), "TIFF signature")
    total, nonzero, blocks, low, high = 0, 0, 0, 65535, 0
    with rasterio.open(source) as raster, MemoryFile(red_header.read_bytes()) as memory:
        require(
            raster.driver == "GTiff"
            and raster.count == 1
            and raster.dtypes == ("uint16",)
            and raster.nodata == 0,
            "Raster type",
        )
        require(
            raster.crs.to_epsg() == 32636
            and projection["MAP_PROJECTION"] == "UTM"
            and projection["DATUM"] == "WGS84"
            and int(projection["UTM_ZONE"]) == 36,
            "Projected CRS agreement",
        )
        require(
            raster.height == int(projection["REFLECTIVE_LINES"])
            and raster.width == int(projection["REFLECTIVE_SAMPLES"])
            and raster.res == (30, 30),
            "Dimensions and resolution",
        )
        for name, row, col in (
            ("UL", 0, 0),
            ("UR", 0, raster.width - 1),
            ("LL", raster.height - 1, 0),
            ("LR", raster.height - 1, raster.width - 1),
        ):
            x, y = raster.xy(row, col)
            require(
                abs(x - float(projection[f"CORNER_{name}_PROJECTION_X_PRODUCT"])) < 1e-6
                and abs(y - float(projection[f"CORNER_{name}_PROJECTION_Y_PRODUCT"])) < 1e-6,
                "MTL corner pixel centers",
            )
        with memory.open() as red:
            require(
                (raster.crs, raster.transform, raster.width, raster.height)
                == (red.crs, red.transform, red.width, red.height),
                "Existing red/NIR grid match",
            )
        aoi = transform(Transformer.from_crs(4326, raster.crs, always_xy=True).transform, geo)
        require(box(*raster.bounds).covers(aoi), "Full sample AOI coverage")
        for _, window in raster.block_windows(1):
            data = raster.read(1, window=window, masked=False)
            total += data.size
            nonzero += int(np.count_nonzero(data))
            low, high = min(low, int(data.min())), max(high, int(data.max()))
            blocks += 1
        require(total == raster.width * raster.height and nonzero > 0, "Complete raster decoding")
        profile = {
            "shape": [raster.height, raster.width],
            "crs": str(raster.crs),
            "transform": list(raster.transform)[:6],
            "dtype": raster.dtypes[0],
        }
    require(digest(source) == source_sha and digest(mtl) == mtl_sha, "Input stable during read")
    if dest.exists():
        require(digest(dest) == source_sha, "Existing destination differs; will not overwrite")
    else:
        shutil.copyfile(source, dest)
    require(digest(dest) == source_sha, "Copy identity")
    out = (
        BASE
        / "manual_landsat_band_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    report = {
        "status": "manual_SR_B5_full_decode_metadata_and_cached_red_grid_verified",
        "analysis_date": "2026-12-08",
        "product": PRODUCT,
        "scene": SCENE,
        "sample_grid": GRID,
        "local_band": dest.relative_to(ROOT).as_posix(),
        "band_sha256": source_sha,
        "band_bytes": dest.stat().st_size,
        "MTL_sha256": mtl_sha,
        "profile": profile,
        "decoded_blocks": blocks,
        "decoded_pixels": total,
        "nonzero_DN_pixels": nonzero,
        "DN_range": [low, high],
        "DN_nonzero_is_quality_acceptance": False,
        "original_download_left_in_place": download.is_file(),
        "new_network_requests": 0,
        "local_file_bytes_are_browser_transfer_measurement": False,
        "old_invalid_mirror_reply_replaced_or_deleted": False,
        "new_feature_label_model_or_final_merge": False,
        "remaining_14_cell_scene_matches_complete": False,
        "retained_inputs": {
            p.relative_to(ROOT).as_posix(): digest(p)
            for p in (mtl, catalog, red_header, geometry_path)
        },
        "producer_sha256": digest(Path(__file__)),
    }
    (out / "readback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(
        json.dumps(
            {
                k: report[k]
                for k in (
                    "status",
                    "band_bytes",
                    "band_sha256",
                    "decoded_blocks",
                    "decoded_pixels",
                    "nonzero_DN_pixels",
                    "DN_range",
                )
            }
        )
    )


if __name__ == "__main__":
    main()
