"""Render an intentionally regional web basemap from public-domain Natural Earth sources."""

import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_bounds

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
WEST, SOUTH, EAST, NORTH = 24.3, 34.3, 38.0, 41.4
WIDTH = 1460


def main():
    sources = ROOT / "outputs/cache/atlas_sources"
    for name, expected in {
        "GRAY_50M_SR.zip": "4e6ff23dec315c00c018c030250ea3157630f83cabb0ff4bee0ebade8647bd6d",
        "ne_50m_land.zip": "0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162",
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
    shade = relief.astype(float) / 255
    image = np.stack(
        [
            np.where(mask, low + (high - low) * shade, water)
            for low, high, water in [(93, 243, 175), (121, 247, 211), (95, 230, 221)]
        ],
        axis=-1,
    )
    output = ROOT / "web/forest-planner/atlas.webp"
    Image.fromarray(image.astype("uint8")).save(output, quality=84, method=6)
    print(f"{output.name}: {WIDTH}×{height}, {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
