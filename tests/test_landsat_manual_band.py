"""Exercise the local substitution through the real five-band diagnostic reader."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest
import rasterio
from affine import Affine
from pyproj import Transformer
from shapely.geometry import box
from shapely.ops import transform

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "manual_resume", ROOT / "scripts/quality/continue_landsat_with_manual_band_v2.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


@pytest.mark.parametrize("qa,finite", [(0, True), (8, False)])
def test_manual_band_used_with_matching_scene_qa(tmp_path, qa, finite):
    affine = Affine(30, 0, 3000000, 0, -30, 4000000)
    paths = {}
    values = dict(red=12000, nir08=18000, swir16=14000, qa_pixel=qa, qa_radsat=0)
    for key, value in values.items():
        file = tmp_path / (key + ".tif")
        with rasterio.open(
            file,
            "w",
            driver="GTiff",
            height=2,
            width=2,
            count=1,
            dtype="uint16",
            crs="EPSG:6933",
            transform=affine,
        ) as dst:
            dst.write(np.full((2, 2), value, dtype="uint16"), 1)
        paths[key] = file

    class Remote:
        last_stop = None

        def __init__(self):
            self.calls = []

        def url(self, href):
            assert href != "nir08", "NIR must never be fetched remotely"
            self.calls.append(href)
            return str(paths[href])

    remote = Remote()
    proxy = module.LocalBandProxy(remote, "nir08", paths["nir08"])
    geo = transform(
        Transformer.from_crs(6933, 4326, always_xy=True).transform,
        box(3000000, 3999940, 3000060, 4000000),
    )
    arrays = module.frozen.read_scene(
        {"id": "same_scene", "assets": {k: k for k in paths}},
        geo,
        affine,
        np.ones((2, 2)),
        proxy,
        tmp_path,
    )
    assert remote.calls == ["red", "swir16", "qa_pixel", "qa_radsat"]
    assert all(np.isfinite(a).all() == finite for a in arrays)
    if finite:
        red, nir, swir = (values[k] * 0.0000275 - 0.2 for k in ("red", "nir08", "swir16"))
        np.testing.assert_allclose(arrays[0], (nir - red) / (nir + red))
        np.testing.assert_allclose(arrays[1], (nir - swir) / (nir + swir))
