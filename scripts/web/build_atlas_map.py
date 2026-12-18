"""Build a regional relief map with CLC 2018 land cover and Natural Earth roads."""

import csv
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

import geopandas as gpd
import numpy as np
import rasterio
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_bounds
from shapely.geometry import box

from scripts.web.build_atlas_places import EXPECTED_SHA256, PROVINCES
from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
WEST, SOUTH, EAST, NORTH = 24.3, 34.3, 38.0, 41.4
WIDTH = 4100
WEB = ROOT / "web/forest-planner"
CLC = ROOT / (
    "outputs/reports/dataset/corine_delivery_review_v1/20261103T212921Z_3cc30ebb/"
    "source/DATA/U2018_CLC2018_V2020_20u1.tif"
)


def neighboring_cities():
    archive = ROOT / "outputs/cache/geonames/TR.zip"
    if digest(archive) != EXPECTED_SHA256:
        raise ValueError("Unexpected GeoNames archive")
    cities = []
    with ZipFile(archive) as raw, io.TextIOWrapper(raw.open("TR.txt"), encoding="utf-8") as source:
        for row in csv.reader(source, delimiter="\t"):
            if row[7] != "PPLA" or row[10] in PROVINCES:
                continue
            lat, lon = map(float, row[4:6])
            if SOUTH < lat < NORTH and WEST < lon < EAST:
                cities.append(
                    {"name": row[1], "latitude": lat, "longitude": lon, "kind": "context"}
                )
    return cities


def regional_roads(archive):
    bounds = (WEST, SOUTH, EAST, NORTH)
    roads = gpd.read_file(f"zip://{archive}", bbox=bounds)
    groups = {}
    for kind in ("Major Highway", "Secondary Highway", "Road"):
        segments = roads.loc[roads["type"] == kind, "geometry"].intersection(box(*bounds))
        lines = segments.explode(index_parts=False).simplify(0.002)
        groups[kind] = [
            [[round(lat, 4), round(lon, 4)] for lon, lat in line.coords]
            for line in lines
            if not line.is_empty and line.geom_type == "LineString"
        ]
        if not groups[kind]:
            raise ValueError(f"Missing road class: {kind}")
    return groups


def main():
    sources = ROOT / "outputs/cache/atlas_sources"
    for name, expected in {
        "GRAY_50M_SR.zip": "4e6ff23dec315c00c018c030250ea3157630f83cabb0ff4bee0ebade8647bd6d",
        "ne_50m_land.zip": "0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162",
        "ne_10m_roads.zip": "880b235383a1e1ccf33f4ea6f82b6755a2ffbce07e3974e412b43e88fe954ae9",
    }.items():
        if digest(sources / name) != expected:
            raise ValueError(f"Natural Earth archive identity mismatch: {name}")
    bounds = transform_bounds("EPSG:4326", "EPSG:3857", WEST, SOUTH, EAST, NORTH)
    left, bottom, right, top = bounds
    height = math.ceil(WIDTH * (top - bottom) / (right - left))
    transform = from_bounds(*bounds, WIDTH, height)
    relief = np.zeros((height, WIDTH), dtype="uint8")
    with rasterio.open(f"zip://{sources / 'GRAY_50M_SR.zip'}!GRAY_50M_SR.tif") as source:
        reproject(
            rasterio.band(source, 1),
            relief,
            dst_crs="EPSG:3857",
            dst_transform=transform,
            resampling=Resampling.bilinear,
        )
    land = gpd.read_file(f"zip://{sources / 'ne_50m_land.zip'}", bbox=(WEST, SOUTH, EAST, NORTH))
    mask = rasterize(
        land.to_crs("EPSG:3857").geometry,
        out_shape=relief.shape,
        transform=transform,
    ).astype(bool)
    if digest(CLC) != "69057d527b4338b89f58cf15693effcf18017611ff48144e5c491d083cf1b004":
        raise ValueError("CLC 2018 source identity mismatch")
    cover = np.zeros_like(relief)
    with rasterio.open(CLC) as source:
        reproject(
            rasterio.band(source, 1),
            cover,
            dst_crs="EPSG:3857",
            dst_transform=transform,
            resampling=Resampling.nearest,
        )
    # Raster values 23–25 correspond to CLC 311, 312, 313. Keep shrubs separate.
    water = (cover >= 40) & (cover <= 44)
    water |= ~mask & ((cover == 0) | (cover >= 45))
    colors = np.full((*cover.shape, 3), [239, 237, 214], dtype=np.uint8)
    colors[(cover >= 1) & (cover <= 11)] = [226, 208, 195]
    colors[(cover >= 26) & (cover <= 29)] = [203, 223, 183]
    colors[(cover >= 23) & (cover <= 25)] = [117, 183, 137]
    shade = (relief.astype(np.float32) - 195) * 0.55
    image = np.clip(colors + shade[:, :, None], 0, 255).astype("uint8")
    image[water] = [164, 213, 230]
    roads = regional_roads(sources / "ne_10m_roads.zip")
    roads["cities"] = neighboring_cities()
    output = WEB / "atlas.webp"
    Image.fromarray(image).save(output, quality=85, method=5)
    (WEB / "atlas-roads.json").write_text(
        json.dumps(roads, separators=(",", ":")), encoding="utf-8"
    )
    print({kind: len(lines) for kind, lines in roads.items()})
    print(f"{output.name}: {WIDTH}×{height}, {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
