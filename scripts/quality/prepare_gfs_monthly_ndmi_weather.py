"""Extract region-size, timestamped GFS f024 inputs for an isolated NDMI pilot."""

import argparse
import math
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from uuid import uuid4

import numpy as np
import rasterio
import requests
from rasterio.io import MemoryFile
from rasterio.windows import Window, from_bounds

from scripts.quality.audit_2022_ndmi_weather_sources import CUTOFFS, GFS
from scripts.quality.audit_atlas_ndmi_panel import REPORTS
from scripts.quality.run_landsat_spatial_compatibility import save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest

TRAIN_DATES = tuple(
    datetime(2021, month, day, tzinfo=UTC)
    for month, days in [(4, (15, 29)), *[(m, (1, 15)) for m in range(5, 11)], (11, (1, 15, 29))]
    for day in days
)
CACHE = ROOT / "outputs/cache/gfs_ndmi_f024_v1"
REGION = (25, 35, 38, 40)
DAYS = 7
MAX_BYTES = 250 * 1024**2
RAIN = ("APCP", "surface", {"0-1 day acc fcst", "0-24 hour acc fcst"}, "[kg/(m^2)]")
STATE = {
    "soil_0_10": ("SOILW", "0-0.1 m below ground", {"24 hour fcst"}, "[Fraction]"),
    "land": ("LAND", "surface", {"24 hour fcst"}, "[Proportion]"),
    "temperature_k": ("TMP", "2 m above ground", {"24 hour fcst"}, "[K]"),
    "dewpoint_k": ("DPT", "2 m above ground", {"24 hour fcst"}, "[K]"),
    "wind_u": ("UGRD", "10 m above ground", {"24 hour fcst"}, "[m/s]"),
    "wind_v": ("VGRD", "10 m above ground", {"24 hour fcst"}, "[m/s]"),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def needed_days(cutoffs):
    return {cutoff - timedelta(days=offset) for cutoff in cutoffs for offset in range(DAYS)}


def archive_url(valid):
    run = valid - timedelta(days=1)
    return f"{GFS}/gfs.{run:%Y%m%d}/00/atmos/gfs.t00z.pgrb2.0p25.f024"


def path_for(valid, suffix):
    return CACHE / f"valid_{valid:%Y%m%d}{suffix}"


class BoundedTransfers:
    def __init__(self):
        self.lock = threading.Lock()
        self.local = threading.local()
        self.reserved = 0
        self.downloaded = 0
        self.requests = 0
        self.deadline = time.monotonic() + 720

    def read(self, url, *, limit, headers=None, status=200):
        with self.lock:
            require(time.monotonic() < self.deadline, "transfer_deadline")
            require(self.reserved + limit <= MAX_BYTES, "total_byte_limit")
            self.reserved += limit
            self.requests += 1
        session = getattr(self.local, "session", None)
        if session is None:
            self.local.session = session = requests.Session()
        body = bytearray()
        try:
            with session.get(
                url, headers=headers, stream=True, allow_redirects=False, timeout=(5, 18)
            ) as response:
                require(response.status_code == status, f"http_{response.status_code}")
                require(int(response.headers.get("Content-Length", 0)) <= limit, "body_over_limit")
                for block in response.iter_content(chunk_size=8192):
                    require(time.monotonic() < self.deadline, "transfer_deadline")
                    require(len(body) + len(block) <= limit, "body_over_limit")
                    body.extend(block)
                return bytes(body), response.headers
        finally:
            with self.lock:
                self.reserved -= limit - len(body)
                self.downloaded += len(body)


def stored_before(headers, valid):
    stored = parsedate_to_datetime(headers["Last-Modified"])
    require(stored < valid and stored >= valid - timedelta(days=1), "source_after_issue")
    return stored.isoformat()


def message_ranges(inventory, valid, fields):
    expected_run = (valid - timedelta(days=1)).strftime("d=%Y%m%d00")
    records = [line.split(":") for line in inventory.decode("ascii").splitlines()]
    require(all(line[2] == expected_run for line in records), "inventory_run_identity")
    result = {}
    for name, (element, level, timings, unit) in fields.items():
        matches = [
            j
            for j, line in enumerate(records)
            if line[3:5] == [element, level] and line[5] in timings
        ]
        require(len(matches) == 1 and matches[0] + 1 < len(records), f"inventory_field_{name}")
        j = matches[0]
        start, end = int(records[j][1]), int(records[j + 1][1])
        require(0 < end - start < 3 * 1024**2, "grib_message_size")
        result[name] = (start, end, unit)
    return result


def decode_region(message, valid, unit):
    require(message.startswith(b"GRIB") and message.endswith(b"7777"), "not_complete_grib")
    with MemoryFile(message) as file, file.open() as raster:
        tags = raster.tags(1)
        require(
            raster.count == 1
            and (raster.width, raster.height) == (1440, 721)
            and math.isclose(raster.transform.a, 0.25)
            and math.isclose(raster.transform.e, -0.25)
            and tags["GRIB_UNIT"] == unit
            and int(tags["GRIB_VALID_TIME"]) == int(valid.timestamp())
            and int(tags["GRIB_REF_TIME"]) == int((valid - timedelta(days=1)).timestamp()),
            "gfs_grid_time_or_unit_mismatch",
        )
        window = from_bounds(*REGION, transform=raster.transform)
        left, top = math.floor(window.col_off), math.floor(window.row_off)
        right = math.ceil(window.col_off + window.width)
        bottom = math.ceil(window.row_off + window.height)
        crop = Window(left, top, right - left, bottom - top)
        return raster.read(1, window=crop, masked=True).filled(np.nan), tuple(
            raster.window_transform(crop)
        )


def load_saved(valid, fields):
    receipt, arrays = path_for(valid, ".json"), path_for(valid, ".npz")
    if not receipt.is_file() or not arrays.is_file():
        return None
    evidence = load(receipt)
    if set(fields) <= set(evidence["fields"]):
        require(digest(arrays) == evidence["arrays_sha256"], "saved_gfs_arrays_changed")
        require(evidence["valid_utc"] == valid.isoformat(), "saved_gfs_time_changed")
        return evidence
    return None


def extract_day(valid, state_needed, budget):
    fields = {"rain_mm": RAIN} | (STATE if state_needed else {})
    retained = load_saved(valid, fields)
    if retained:
        return retained
    url = archive_url(valid)
    inventory, inventory_headers = budget.read(url + ".idx", limit=64 * 1024)
    inventory_time = stored_before(inventory_headers, valid)
    ranges = message_ranges(inventory, valid, fields)
    arrays, receipts, transform, etag, stored = {}, {}, None, None, None
    with rasterio.Env(GRIB_NORMALIZE_UNITS="NO", GRIB_ADJUST_LONGITUDE_RANGE="YES"):
        for field, (start, end, unit) in ranges.items():
            headers = {"Range": f"bytes={start}-{end - 1}"}
            if etag:
                headers["If-Match"] = etag
            body, response = budget.read(url, limit=end - start, headers=headers, status=206)
            content_range = response["Content-Range"].split("/", 1)[0]
            require(
                content_range == f"bytes {start}-{end - 1}" and len(body) == end - start,
                "wrong_grib_byte_range",
            )
            actual_time = stored_before(response, valid)
            require(
                etag is None or (response["ETag"], actual_time) == (etag, stored),
                "gfs_object_changed_between_messages",
            )
            etag, stored = response["ETag"], actual_time
            array, affine = decode_region(body, valid, unit)
            require(transform is None or transform == affine, "gfs_band_alignment")
            arrays[field] = array
            receipts[field] = [start, end, unit]
            transform = affine
    unique = uuid4().hex
    tmp = path_for(valid, f"_{unique}.npz")
    np.savez_compressed(tmp, **arrays)
    tmp.replace(path_for(valid, ".npz"))
    evidence = {
        "url": url,
        "valid_utc": valid.isoformat(),
        "inventory_stored_utc": inventory_time,
        "data_stored_utc": stored,
        "etag": etag,
        "fields": receipts,
        "crop_transform": transform,
        "crop_shape": list(arrays["rain_mm"].shape),
        "arrays_sha256": digest(path_for(valid, ".npz")),
    }
    save(path_for(valid, ".json"), evidence)
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=("training", "panel", "all"), required=True)
    args = parser.parse_args()
    cutoffs = {"training": TRAIN_DATES, "panel": CUTOFFS, "all": TRAIN_DATES + CUTOFFS}[args.group]
    days = sorted(needed_days(cutoffs))
    CACHE.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC)
    out = REPORTS / "gfs_ndmi_weather_v1" / (now.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), f"{len(days)} dates", flush=True)
    budget = BoundedTransfers()
    results = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        jobs = {pool.submit(extract_day, day, day in cutoffs, budget): day for day in days}
        for index, job in enumerate(as_completed(jobs), start=1):
            day = jobs[job]
            try:
                job.result()
                result = {"receipt_sha256": digest(path_for(day, ".json"))}
            except (ValueError, KeyError, TypeError, OSError, requests.RequestException) as exc:
                result = {"error": str(exc) if isinstance(exc, ValueError) else type(exc).__name__}
            results[day.date().isoformat()] = result
            if index % 20 == 0 or "error" in result:
                print(
                    index, "/", len(days), day.date(), result.get("error", "complete"), flush=True
                )
    failures = sum("error" in result for result in results.values())
    save(
        out / "readback.json",
        {
            "group": args.group,
            "cutoffs_utc": [date.isoformat() for date in cutoffs],
            "requests": budget.requests,
            "new_body_bytes": budget.downloaded,
            "failures": failures,
            "weather_days": dict(sorted(results.items())),
        },
    )
    print(f"Verified {len(days) - failures}/{len(days)} dates; {budget.downloaded} new bytes.")


if __name__ == "__main__":
    main()
