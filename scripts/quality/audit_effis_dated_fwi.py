"""Check seven dated point values per province against the same service's GeoTIFF."""

import argparse
import hashlib
import json
import math
import time
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from uuid import uuid4

from rasterio.errors import RasterioError
from rasterio.io import MemoryFile

from scripts.quality.audit_atlas_effis_week import POINTS
from scripts.web.serve_forest_planner import ROOT
from wildfire_risk_prediction.atlas_fire_weather import (
    CATALOG,
    HOST,
    SOURCE_ERRORS,
    WMS,
    ZONE,
    listed_dates,
    read_response,
)
from wildfire_risk_prediction.fire_weather_service import parse_indices, point_parameters


def map_url(lon, lat, day):
    params = point_parameters(lon, lat, day)
    return (
        HOST
        + "/gwis?"
        + urlencode(
            {
                **{k: params[k] for k in ("SERVICE", "VERSION", "STYLES", "SRS", "BBOX", "TIME")},
                "REQUEST": "GetMap",
                "LAYERS": "ecmwf.fwi",
                "FORMAT": "image/tiff",
                "WIDTH": 5,
                "HEIGHT": 5,
                "TRANSPARENT": "true",
                "SINGLETILE": "false",
            }
        )
    )


def centre(raw, lon, lat):
    if not raw.startswith((b"II*\x00", b"MM\x00*")):
        raise ValueError("not_tiff")
    with MemoryFile(raw) as mem, mem.open() as image:
        if (image.driver, image.shape, image.count, image.crs) != ("GTiff", (5, 5), 1, "EPSG:4326"):
            raise ValueError("unexpected_grid")
        if any(abs(a - b) > 1e-6 for a, b in zip(image.xy(2, 2), (lon, lat), strict=True)):
            raise ValueError("misaligned_pixel")
        value = float(image.read(1, masked=True)[2, 2])
        if not math.isfinite(value) or value < 0:
            raise ValueError("invalid_pixel")
        return value


def compare(lon, lat, day, fetch):
    row = {"time_utc_date": day}
    for name, url, allowed, cap in (
        ("point", WMS + "?" + urlencode(point_parameters(lon, lat, day)), ("text/html",), 8192),
        ("map", map_url(lon, lat, day), ("image/tiff",), 32768),
    ):
        try:
            raw = fetch(url, allowed, cap)
            row[name + "_sha256"] = hashlib.sha256(raw).hexdigest()
            row[name] = (
                parse_indices(raw.decode())["fwi"] if name == "point" else centre(raw, lon, lat)
            )
        except (*SOURCE_ERRORS, RasterioError) as error:
            row[name + "_error"] = type(error).__name__
        row[name + "_access_utc"] = datetime.now(UTC).isoformat()
    # An empty map can be zero-filled. Never use it to fill a missing point.
    row["status"] = "incomplete"
    if "point" in row and "map" in row:
        row["status"] = (
            "match"
            if math.isclose(row["point"], row["map"], rel_tol=1e-6, abs_tol=1e-6)
            else "different"
        )
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, action="store_true")
    parser.parse_args()
    now = datetime.now(UTC)
    start = now.astimezone(ZONE).date()
    raw = read_response(CATALOG, ("application/xml", "text/xml"), 4 * 1024**2)
    days = listed_dates(raw)
    output = (
        ROOT
        / "outputs/reports/dataset/effis_dated_fwi_v1"
        / (now.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True)
    rows = []
    report = {
        "catalog_sha256": hashlib.sha256(raw).hexdigest(),
        "catalog_last": max(days),
        "start_utc": now.isoformat(),
        "points": POINTS,
        "records": rows,
        "run_verified": False,
        "source": "EU Copernicus EFFIS ECMWF WMS (CC BY 4.0)",
        "data": "https://forest-fire.emergency.copernicus.eu/applications/data-and-services",
        "license": "https://creativecommons.org/licenses/by/4.0/",
    }

    def fetch(*args):
        time.sleep(1.8)
        return read_response(*args)

    print(output.relative_to(ROOT), flush=True)
    for province, (lon, lat) in POINTS.items():
        for i in range(7):
            day = (start + timedelta(days=i)).isoformat()
            row = (
                compare(lon, lat, day, fetch)
                if day in days
                else {"time_utc_date": day, "status": "not_listed"}
            )
            rows.append({"province": province, **row})
            (output / "readback.json").write_text(
                json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
            )
        print(province, sum(r["status"] == "match" for r in rows[-7:]), "/7", flush=True)
    if any(r["status"] != "match" for r in rows):
        raise SystemExit("Review missing or differing values.")


if __name__ == "__main__":
    main()
