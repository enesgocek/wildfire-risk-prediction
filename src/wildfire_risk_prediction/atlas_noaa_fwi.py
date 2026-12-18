"""Regional NOAA/CPC FWI values with documented run and calendar dates."""

import json
import math
import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from http.client import HTTPException
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock, Thread
from time import monotonic
from urllib.error import URLError
from urllib.request import build_opener
from zoneinfo import ZoneInfo

import numpy as np

from wildfire_risk_prediction.atlas_weather import FixedEndpoint

CATALOG_URL = "https://ftp.cpc.ncep.noaa.gov/CPC/ID/FWI/"
CACHE_PATH = Path("outputs/cache/atlas_noaa_fwi")
ROLLING_FILE = "current.nc"
ZONE = ZoneInfo("Europe/Istanbul")
CYCLE_NAME = re.compile(r"gefs_fwi_(\d{8})_00z_ensmean\.nc")
MAX_BYTES = 96 * 1024**2
MAX_RUN_AGE = timedelta(hours=72)
CHECK_INTERVAL = timedelta(hours=6)
RETRY_INTERVAL = timedelta(minutes=5)
# Native centers from 42°N to 34°N and 24°E to 38°E.
REGION = (slice(None), slice(96, 113), slice(48, 77))
SOURCE_ERRORS = (
    HTTPException,
    OSError,
    URLError,
    ValueError,
    TypeError,
    KeyError,
    ImportError,
    OverflowError,
)


def cycle_start(filename):
    match = CYCLE_NAME.fullmatch(filename)
    if not match:
        raise ValueError("unexpected NOAA forecast filename")
    return datetime.strptime(match[1], "%Y%m%d").replace(tzinfo=UTC)


def read_cycle(path, expected_run, subset=(slice(7), slice(None), slice(None))):
    import h5py  # Optional current-inputs dependency.

    def attribute(dataset, key):
        value = dataset.attrs[key]
        return value.decode("utf-8") if isinstance(value, bytes) else str(value)

    if not 0 < path.stat().st_size <= MAX_BYTES:
        raise ValueError("NOAA forecast file exceeds size limit")
    with h5py.File(path, "r") as file:
        time = file["time"]
        fwi = file["fwi"]
        run = datetime.strptime(attribute(file, "cycle_date"), "%Y-%m-%d").replace(tzinfo=UTC)
        creation = datetime.fromisoformat(attribute(file, "creation_date"))
        expected_origin = (run + timedelta(days=1)).strftime("days since %Y-%m-%d %H:%M:%S")
        if (
            attribute(file, "institution") != "NOAA/NWS/NCEP Climate Prediction Center (CPC)"
            or (expected_run is not None and run != expected_run)
            or attribute(file, "cycle_hour") != "00Z"
            or attribute(file, "model") != "GEFS Ensemble Mean"
            or attribute(time, "units") != expected_origin
            or attribute(time, "calendar") != "proleptic_gregorian"
            or creation.utcoffset() != timedelta(0)
            or creation < run
            or not np.array_equal(time[:], np.arange(16))
            or not np.array_equal(file["lead_day"][:], np.arange(1, 17))
        ):
            raise ValueError("NOAA forecast time metadata does not match its model cycle")
        latitude = file["latitude"][:]
        longitude = file["longitude"][:]
        if (
            not np.array_equal(latitude, np.arange(90, -90.5, -0.5))
            or not np.array_equal(longitude, np.arange(0, 360, 0.5))
            or fwi.shape != (16, len(latitude), len(longitude))
            or [list(dimension.keys()) for dimension in fwi.dims]
            != [["time"], ["latitude"], ["longitude"]]
            or attribute(fwi, "standard_name") != "fire_weather_index"
            or attribute(fwi, "units") != "1"
            or not np.isnan(fwi.attrs["_FillValue"]).all()
        ):
            raise ValueError("unexpected NOAA FWI axes, variable or missing data convention")
        return run, creation, latitude[subset[1]], longitude[subset[2]], fwi[subset]


@dataclass(frozen=True)
class RegionalForecast:
    run: datetime
    creation: datetime
    latitude: np.ndarray
    longitude: np.ndarray
    values: np.ndarray

    @classmethod
    def read(cls, path):
        expected_run = None if path.name == ROLLING_FILE else cycle_start(path.name)
        return cls(*read_cycle(path, expected_run, REGION))

    def for_days(self, longitude, latitude, days, now):
        if not self.run <= self.creation <= now < self.run + MAX_RUN_AGE:
            return {"state": "stale"}
        if not (
            self.longitude[0] <= longitude <= self.longitude[-1]
            and self.latitude[-1] <= latitude <= self.latitude[0]
        ):
            return {"state": "outside"}
        row = np.abs(self.latitude - latitude).argmin()
        column = np.abs(self.longitude - longitude).argmin()
        today = now.astimezone(ZONE).date()
        first = (self.run + timedelta(days=1)).astimezone(ZONE).date()
        from_day = self.creation.astimezone(ZONE).date()
        values = {}
        for day in days:
            offset = (day - first).days
            if day < max(today, from_day) or not 0 <= offset < len(self.values):
                continue
            value = float(self.values[offset, row, column])
            if math.isfinite(value) and value >= 0:
                values[day.isoformat()] = value
        if not values:
            return {"state": "unavailable"}
        return {
            "state": "available",
            "provider": "NOAA/CPC · GEFS",
            "grid_degrees": 0.5,
            "run_utc": self.run.isoformat(),
            "created_utc": self.creation.isoformat(),
            "days": values,
        }


def latest_filename(opener):
    with opener.open(CATALOG_URL + "catalog.json", timeout=12) as response:
        body = response.read(2 * 1024**2 + 1)
    if len(body) > 2 * 1024**2:
        raise ValueError("NOAA catalog exceeds size limit")
    catalog = json.loads(body)
    if not isinstance(catalog["dates"], list) or not catalog["dates"]:
        raise ValueError("empty NOAA catalog")
    day = catalog["dates"][0]
    entry = catalog["datasets"][day]["netcdf"]
    filename = entry["path"]
    if cycle_start(filename).date().isoformat() != day or entry["cycle"] != "00Z":
        raise ValueError("NOAA catalog cycle and file name disagree")
    return filename


def download_cycle(opener, path):
    deadline = monotonic() + 150
    with opener.open(CATALOG_URL + path.name, timeout=15) as response, path.open("xb") as target:
        size = int(response.headers["Content-Length"])
        if response.status != 200 or not 0 < size <= MAX_BYTES:
            raise ValueError("unexpected NOAA download")
        remaining = size
        while remaining > 0:
            if monotonic() >= deadline:
                raise TimeoutError("NOAA file download expired")
            chunk = response.read(min(remaining, 512 * 1024))
            if not chunk:
                raise OSError("incomplete NOAA forecast")
            target.write(chunk)
            remaining -= len(chunk)


class AtlasNoaaFwi:
    def __init__(self, cache, now):
        self.cache = cache
        self.lock = Lock()
        self.check_again = now
        self.refreshing = False
        self.reader_available = find_spec("h5py") is not None
        self.forecast = self._read_cached(now) if self.reader_available else None

    def _read_cached(self, now):
        archived = sorted(self.cache.glob("gefs_fwi_*_00z_ensmean.nc"), reverse=True)
        for path in [self.cache / ROLLING_FILE, *archived]:
            try:
                if path.name != ROLLING_FILE and not (
                    now - MAX_RUN_AGE < cycle_start(path.name) <= now
                ):
                    continue
                forecast = RegionalForecast.read(path)
                if forecast.creation <= now < forecast.run + MAX_RUN_AGE:
                    return forecast
            except SOURCE_ERRORS:
                continue
        return None

    def _refresh(self, now):
        delay = RETRY_INTERVAL
        try:
            opener = build_opener(FixedEndpoint())
            filename = latest_filename(opener)
            run = cycle_start(filename)
            if not now - MAX_RUN_AGE < run <= now:
                return
            with self.lock:
                if self.forecast and self.forecast.run >= run:
                    delay = CHECK_INTERVAL
                    return
            self.cache.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=self.cache) as folder:
                partial = Path(folder) / filename
                download_cycle(opener, partial)
                forecast = RegionalForecast.read(partial)
                if forecast.creation > now:
                    return
                partial.replace(self.cache / ROLLING_FILE)
            with self.lock:
                self.forecast = forecast
                delay = CHECK_INTERVAL
        except SOURCE_ERRORS:
            pass
        finally:
            with self.lock:
                self.check_again = now + delay
                self.refreshing = False

    def for_days(self, longitude, latitude, days, now):
        if not days:
            return {"state": "outside"}
        if not self.reader_available:
            return {"state": "unavailable"}
        with self.lock:
            if not self.refreshing and now >= self.check_again:
                self.refreshing = True
                Thread(target=self._refresh, args=(now,), daemon=True).start()
            forecast = self.forecast
            refreshing = self.refreshing
        if forecast:
            result = forecast.for_days(longitude, latitude, days, now)
            if result["state"] != "stale":
                return result
        return {"state": "updating" if refreshing else "unavailable"}
