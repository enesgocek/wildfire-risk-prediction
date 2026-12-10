"""Verify historical Landsat object timestamps and test as-of observation support."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import numpy as np
import pandas as pd
import requests
from shapely.geometry import shape

from scripts.quality.audit_atlas_ndmi_panel import (
    PANEL,
    PERIODS,
    PRODUCT_ID,
    REPORTS,
    within,
)
from scripts.quality.audit_izmir_usgs_landsat import grid_for, summarize
from scripts.quality.run_landsat_spatial_compatibility import ASSETS, save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest

PANEL_REPORTS = {
    "summer": (
        "20261210T012234Z_e4b510b8",
        "61374790f42bf6b68127d2bd4f9e087de172faa0b67b84a804967a5c5a3a70c8",
    ),
    "autumn": (
        "20261210T012234Z_639fc3fe",
        "914b096b91b684bc193ddae2e1e326be4c191b907109babad5f4b238fa07c96c",
    ),
}
ACCOUNT = "landsateuwest"
CONTAINER = "landsat-c2"
TOKEN_URL = f"https://planetarycomputer.microsoft.com/api/sas/v1/token/{ACCOUNT}/{CONTAINER}"
SOURCE_HOST = f"{ACCOUNT}.blob.core.windows.net"
MAX_HEADS = 320


def header_time(value):
    stamp = parsedate_to_datetime(value)
    if stamp.tzinfo is None:
        raise ValueError("missing_timezone")
    return stamp.astimezone(UTC)


def timestamp(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("missing_timezone")
    return stamp.astimezone(UTC)


def load_panel():
    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    cells = {
        f["properties"]["grid_id"]: shape(f["geometry"])
        for f in load(geometry)["features"]
        if f["properties"]["grid_id"] in PANEL.values()
    }
    cases, all_assets = [], set()
    for period, (name, identity) in PANEL_REPORTS.items():
        run = REPORTS / "atlas_ndmi_panel_v1" / name
        report = load(run / "readback.json", identity)
        if digest(geometry) != report["grid_sha256"]:
            raise ValueError("panel_geometry_changed")
        for label, saved in report["results"].items():
            cell = PANEL[label]
            geo = cells[cell]
            file = run / cell / "mirror_catalog.json"
            scenes = {}
            catalog = load(file, saved["catalogues"]["mirror"]["sha256"])
            for item in catalog["features"]:
                dates = PERIODS[period]
                acquired = timestamp(item["properties"]["datetime"])
                match = PRODUCT_ID.fullmatch(item["id"])
                if not match or not dates[0] - timedelta(days=60) <= acquired < dates[-1]:
                    continue
                if not shape(item["geometry"]).intersects(geo):
                    continue
                key = match[1].replace("_L2SR_", "_L2SP_")
                assets = {band: item["assets"][band]["href"] for band in ASSETS}
                if key in scenes:
                    raise ValueError("duplicate_exact_acquisition")
                if any(
                    urlsplit(url).netloc != SOURCE_HOST
                    or urlsplit(url).scheme != "https"
                    or not urlsplit(url).path.startswith(f"/{CONTAINER}/")
                    or urlsplit(url).query
                    or urlsplit(url).fragment
                    for url in assets.values()
                ):
                    raise ValueError("unexpected_unsigned_asset")
                scenes[key] = {
                    "id": item["id"],
                    "datetime": acquired.isoformat(),
                    "catalog_created": item["properties"].get("created"),
                    "catalog_updated": item["properties"].get("updated"),
                    "assets": assets,
                }
                all_assets.update(assets.values())
            cases.append((period, label, cell, geo, saved, scenes))
    if not 0 < len(all_assets) <= MAX_HEADS:
        raise ValueError("asset_count_out_of_bounds")
    return cases, all_assets


def asset_receipt(url, token, deadline):
    if time.monotonic() >= deadline:
        return {"stop": "head_deadline"}
    try:
        with requests.head(
            url + "?" + token,
            headers={"x-ms-version": "2020-04-08"},
            timeout=(5, 10),
            allow_redirects=False,
        ) as response:
            if response.status_code != 200:
                return {"stop": f"http_{response.status_code}"}
            created = header_time(response.headers["x-ms-creation-time"])
            modified = header_time(response.headers["Last-Modified"])
            server = header_time(response.headers["Date"])
            size = int(response.headers["Content-Length"])
            etag = response.headers["ETag"]
            if not (
                created <= modified <= server and size > 0 and etag and not etag.startswith("W/")
            ):
                return {"stop": "invalid_blob_identity"}
            return {
                "status": 200,
                "storage_created_utc": created.isoformat(),
                "storage_last_modified_utc": modified.isoformat(),
                "server_response_utc": server.isoformat(),
                "content_length": size,
                "etag": etag,
            }
    except (requests.RequestException, ValueError, TypeError, KeyError) as exc:
        return {"stop": type(exc).__name__}


def request_asset_receipts(assets):
    if not 0 < len(assets) <= MAX_HEADS or any(
        (parsed := urlsplit(url)).scheme != "https"
        or parsed.netloc != SOURCE_HOST
        or not parsed.path.startswith(f"/{CONTAINER}/")
        or parsed.query
        or parsed.fragment
        for url in assets
    ):
        raise ValueError("unexpected_asset_scope")
    with requests.get(TOKEN_URL, timeout=(5, 12), allow_redirects=False) as response:
        if response.status_code != 200:
            raise ValueError(f"token_http_{response.status_code}")
        token = response.json()["token"]
    urls = sorted(assets)
    deadline = time.monotonic() + 180
    with ThreadPoolExecutor(max_workers=5) as pool:
        return dict(
            zip(urls, pool.map(lambda url: asset_receipt(url, token, deadline), urls), strict=True)
        )


def conservative_timestamp(scene, receipts):
    """Use the newest timestamp across a dated item and all five exact objects."""
    try:
        acquired = timestamp(scene["datetime"])
        stamps = [timestamp(scene["catalog_created"])]
        if scene["catalog_updated"]:
            stamps.append(timestamp(scene["catalog_updated"]))
        for path in scene["assets"].values():
            asset = receipts[path]
            if asset.get("status") != 200:
                return None
            stamps += [
                timestamp(asset["storage_created_utc"]),
                timestamp(asset["storage_last_modified_utc"]),
            ]
        if any(stamp < acquired for stamp in stamps):
            return None
        return max(stamps)
    except (KeyError, TypeError, ValueError):
        return None


def historical_case(period, geo, report, scenes, receipts):
    _, weights = grid_for(geo)
    keys = {row["id"]: key for key, row in scenes.items()}
    arrays = {}
    for file, identity in report["cached_sha256"].items():
        path = ROOT / file
        key = keys[Path(file).stem]
        if digest(path) != identity or key in arrays:
            raise ValueError("cached_panel_arrays_changed")
        with np.load(path, allow_pickle=False) as archive:
            values = [archive["ndvi"], archive["ndmi"]]
        if any(value.shape != weights.shape for value in values):
            raise ValueError("incompatible_panel_array")
        arrays[key] = values
    row_times = {key: conservative_timestamp(scene, receipts) for key, scene in scenes.items()}
    result = {}
    for date in PERIODS[period]:
        day = date.date().isoformat()
        if report["dates"][day].get("stop"):
            result[day] = {"status": "no_accepted_baseline_record"}
            continue
        scope = within(scenes, date)
        qualified = {
            key: row
            for key, row in scope.items()
            if row_times[key] and row_times[key] < date and key in arrays
        }
        missing_time = sum(row_times[key] is None for key in scope)
        dated = [(timestamp(row["datetime"]), arrays[key]) for key, row in qualified.items()]
        summaries = None
        if any(date - timedelta(days=30) <= acquired < date for acquired, _ in dated):
            summaries, _ = summarize(dated, weights, pd.Series(dtype=float), reference=date)
        result[day] = {
            "mirror_scenes": len(scope),
            "unknown_timestamp_scenes": missing_time,
            "qualified_60d_scenes": len(qualified),
            "excluded_by_timestamp": [
                row["id"] for key, row in scope.items() if row_times[key] and row_times[key] >= date
            ],
            "usgs_only_without_historical_witness": report["dates"][day]["only_usgs"],
            "windows": summaries,
            "weather_as_of_cutoff": False,
            "prediction": None,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retained-heads", help="Replay a saved unsigned object receipt JSON.")
    args = parser.parse_args()
    cases, assets = load_panel()
    started = datetime.now(UTC)
    out = (
        REPORTS
        / "atlas_ndmi_availability_v1"
        / (started.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    if args.retained_heads:
        receipts = json.loads((ROOT / args.retained_heads).read_bytes())
    else:
        receipts = request_asset_receipts(assets)
    if receipts.keys() != assets:
        raise ValueError("asset_evidence_scope_changed")
    save(out / "asset_heads.json", receipts)
    cases_by_period = {}
    for period, label, _, geo, saved, scenes in cases:
        cases_by_period.setdefault(period, {})[label] = historical_case(
            period, geo, saved, scenes, receipts
        )
    save(
        out / "readback.json",
        {
            "checked_at_utc": datetime.now(UTC).isoformat(),
            "available_evidence": "mirror_catalog_and_storage_object_timestamps",
            "original_publication_timestamps_verified": False,
            "asset_receipt_sha256": digest(out / "asset_heads.json"),
            "asset_count": len(assets),
            "successful_heads": sum(h.get("status") == 200 for h in receipts.values()),
            "downloaded_new_raster_bodies": False,
            "weather_known_at_2022_reference_cutoff": False,
            "historical_prediction_calls": 0,
            "historical_panel_sources": PANEL_REPORTS,
            "results": cases_by_period,
        },
    )


if __name__ == "__main__":
    main()
