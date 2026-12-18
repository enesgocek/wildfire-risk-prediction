"""A dated weather forecast for the atlas, independent of EFFIS classes."""

import json
import math
from collections import OrderedDict, deque
from datetime import UTC, timedelta
from http.client import HTTPException
from threading import Lock
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, build_opener
from zoneinfo import ZoneInfo

from wildfire_risk_prediction.forest_planner import point_key

ENDPOINT = "https://single-runs-api.open-meteo.com/v1/forecast"
ZONE = ZoneInfo("Europe/Istanbul")
UNITS = {"temperature_2m": "°C", "relative_humidity_2m": "%", "wind_speed_10m": "km/h"}
HOUR = timedelta(hours=1)
MAX_HOURS = 240
MAX_BYTES = 64 * 1024


class FixedEndpoint(HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


def run_for(now):
    # Allow time for the provider to ingest the ECMWF run.
    ready = now.astimezone(UTC) - timedelta(hours=7)
    return ready.replace(hour=ready.hour // 6 * 6, minute=0, second=0, microsecond=0)


def valid_number(value, minimum, maximum):
    return type(value) in (float, int) and math.isfinite(value) and minimum <= value <= maximum


def precipitation_by_day(data, run, length):
    precipitation = data["hourly"].get("precipitation")
    if (
        data["hourly_units"].get("precipitation") != "mm"
        or not isinstance(precipitation, list)
        or len(precipitation) != length
    ):
        return {}
    totals = {}
    for i, value in enumerate(precipitation[1:], start=1):
        # The value at midnight belongs to the previous day's final hour.
        hour_start = (run + (i - 1) * HOUR).astimezone(ZONE)
        totals.setdefault(hour_start.date().isoformat(), []).append(value)
    return {
        day: math.fsum(values)
        for day, values in totals.items()
        if len(values) == 24 and all(valid_number(value, 0, 500) for value in values)
    }


def read_daily_weather(data, run, longitude, latitude):
    if not isinstance(data, dict) or any(
        not isinstance(data.get(field), dict) for field in ("hourly_units", "hourly")
    ):
        raise ValueError("invalid weather payload")
    if data["utc_offset_seconds"] != 0 or any(
        data["hourly_units"].get(key) != unit for key, unit in UNITS.items()
    ):
        raise ValueError("unexpected forecast units or time zone")
    if not (
        valid_number(data["longitude"], longitude - 0.2, longitude + 0.2)
        and valid_number(data["latitude"], latitude - 0.2, latitude + 0.2)
    ):
        raise ValueError("forecast grid is too far from requested point")
    hourly = data["hourly"]
    if not all(isinstance(hourly.get(field), list) for field in ("time", *UNITS)):
        raise ValueError("invalid forecast series")
    times = hourly["time"]
    if not 1 <= len(times) <= MAX_HOURS or any(len(hourly[key]) != len(times) for key in UNITS):
        raise ValueError("unexpected forecast length")
    precipitation = precipitation_by_day(data, run, len(times))

    days = {}
    for i, timestamp in enumerate(times):
        utc_time = run + i * HOUR
        if timestamp != utc_time.strftime("%Y-%m-%dT%H:%M"):
            raise ValueError("forecast is not consecutive or starts at a different run")
        local_time = utc_time.astimezone(ZONE)
        values = tuple(hourly[key][i] for key in UNITS)
        days.setdefault(local_time.date().isoformat(), []).append((local_time, values))

    result = {}
    for day, rows in days.items():
        if any(
            not all(
                valid_number(value, lo, hi)
                for value, (lo, hi) in zip(values, ((-90, 65), (0, 100), (0, 500)), strict=True)
            )
            for _, values in rows
        ):
            continue
        temperature, humidity, wind = zip(*(values for _, values in rows), strict=True)
        result[day] = {
            "temperature_min_c": min(temperature),
            "temperature_max_c": max(temperature),
            "humidity_min_pct": min(humidity),
            "wind_max_kmh": max(wind),
            "precipitation_mm": precipitation.get(day),
            "hours": len(rows),
            "first_hour": rows[0][0].strftime("%H:%M"),
            "last_hour": rows[-1][0].strftime("%H:%M"),
        }
    return result


def fetch_weather(longitude, latitude, run):
    query = urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ",".join((*UNITS, "precipitation")),
            "models": "ecmwf_ifs",
            "run": run.strftime("%Y-%m-%dT%H:%M"),
            "timezone": "GMT",
            "forecast_days": 10,
            "cell_selection": "nearest",
        }
    )
    with build_opener(FixedEndpoint()).open(f"{ENDPOINT}?{query}", timeout=4) as reply:
        if reply.headers.get_content_type() != "application/json":
            raise ValueError("expected forecast JSON")
        body = reply.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("forecast exceeds response budget")
    return read_daily_weather(json.loads(body), run, float(longitude), float(latitude))


class AtlasWeather:
    def __init__(self, fetch=fetch_weather):
        self.fetch = fetch
        self.cache = OrderedDict()
        self.requests = deque()
        self.in_flight = set()
        self.lock = Lock()

    def for_days(self, longitude, latitude, requested_days, now):
        if not requested_days:
            return {"state": "outside"}
        point = point_key(longitude, latitude)
        run = run_for(now)
        last_day = (run + (MAX_HOURS - 1) * HOUR).astimezone(ZONE).date().isoformat()
        if min(requested_days) > last_day:
            return {"state": "unavailable"}
        latest = self._for_run(point, run, requested_days, now)
        # Some intermediate runs stop before the end of a seven-day calendar.
        # Keep a single issued forecast. Never fill gaps by mixing hours or cycles.
        if (
            run.hour in (6, 18)
            and latest["state"] == "available"
            and max(latest["days"], default="") < max(requested_days)
        ):
            previous = self._for_run(point, run - timedelta(hours=6), requested_days, now)
            if (
                previous["state"] == "available"
                and set(previous["days"]) == set(requested_days)
                and len(previous["days"]) > len(latest["days"])
            ):
                return previous
        return latest

    def _for_run(self, point, run, requested_days, now):
        key = (*point, run)
        with self.lock:
            cached = self.cache.get(key)
            if cached and now < cached[0]:
                return self._select(cached[1], requested_days)
            while self.requests and now - self.requests[0] >= timedelta(days=1):
                self.requests.popleft()
            if (
                key in self.in_flight
                or len(self.in_flight) >= 3
                or len(self.requests) >= 200
                or sum(now - stamp < timedelta(minutes=1) for stamp in self.requests) >= 20
            ):
                return {"state": "busy"}
            self.requests.append(now)
            self.in_flight.add(key)

        result = {"state": "unavailable"}
        try:
            data = self.fetch(*point, run)
            result = {"state": "available", "run_utc": run.isoformat(), "days": data}
        except (HTTPException, URLError, OSError, ValueError, TypeError, KeyError, OverflowError):
            pass
        finally:
            with self.lock:
                self.in_flight.remove(key)
                ttl = timedelta(minutes=15 if result["state"] == "available" else 1)
                self.cache[key] = (now + ttl, result)
                self.cache.move_to_end(key)
                if len(self.cache) > 160:
                    self.cache.popitem(last=False)
        return self._select(result, requested_days)

    @staticmethod
    def _select(result, requested_days):
        if result["state"] != "available":
            return result
        return {
            **result,
            "days": {day: result["days"][day] for day in requested_days if day in result["days"]},
        }
