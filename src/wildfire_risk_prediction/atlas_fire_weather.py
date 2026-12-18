"""Dated EFFIS point readings. No run, publication time or class is inferred."""

import hashlib
from collections import OrderedDict, deque
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from http.client import HTTPException
from threading import Lock
from urllib.parse import urlencode
from urllib.request import build_opener
from xml.etree import ElementTree as ET

from wildfire_risk_prediction.atlas_weather import ZONE, FixedEndpoint
from wildfire_risk_prediction.fire_weather_service import parse_indices, point_parameters
from wildfire_risk_prediction.forest_planner import DayEvidence, ForestPlanner, point_key

HOST = "https://maps.effis.emergency.copernicus.eu"
CATALOG = HOST + "/effist/wmts/1.0.0/WMTSCapabilities.xml"
WMS = HOST + "/gwis/wms"
SOURCE_ERRORS = (HTTPException, OSError, ValueError, ET.ParseError)
POINT_TTL = timedelta(minutes=15)


def read_response(url, allowed, cap):
    with build_opener(FixedEndpoint()).open(url, timeout=4) as reply:
        if reply.status != 200 or reply.headers.get_content_type() not in allowed:
            raise ValueError("unexpected_effis_response")
        raw = reply.read(cap + 1)
    if not raw or len(raw) > cap:
        raise ValueError("effis_response_size")
    return raw


def listed_dates(raw):
    text = raw.decode("utf-8")
    if "\x00" in text or "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise ValueError("invalid_effis_catalog")
    layers = ET.fromstring(text).findall("./{*}Contents/{*}Layer")
    (layer,) = [row for row in layers if row.findtext("{*}Identifier") == "ecmwf.fwi"]
    (axis,) = layer.findall("{*}Dimension")
    if axis.findtext("{*}Identifier") != "time":
        raise ValueError("unexpected_effis_dimension")
    dates = {row.text for row in axis.findall("{*}Value")}
    if not dates or any(not d or date.fromisoformat(d).isoformat() != d for d in dates):
        raise ValueError("invalid_effis_dates")
    return dates


class AtlasFireWeather:
    """Coordinates and dates are checked by the planner before any remote request."""

    def __init__(self, read=read_response, clock=lambda: datetime.now(UTC)):
        self.read = read
        self.clock = clock
        self.lock = Lock()
        self.catalog_lock = Lock()
        self.catalog = None
        self.cache = OrderedDict()
        self.attempts = deque()
        self.pending = set()
        self.workers = ThreadPoolExecutor(max_workers=3)

    def close(self):
        self.workers.shutdown(cancel_futures=True)

    def _dates(self, now):
        with self.catalog_lock:
            if self.catalog and now < self.catalog[0]:
                return self.catalog[1]
            try:
                raw = self.read(CATALOG, ("application/xml", "text/xml"), 4 * 1024**2)
                result = listed_dates(raw)
            except SOURCE_ERRORS:
                result = None
            self.catalog = (now + timedelta(minutes=60 if result else 2), result)
            return result

    def _point(self, key):
        lon, lat, day = key
        result = ("source_unavailable", None)
        try:
            params = point_parameters(float(lon), float(lat), day)
            raw = self.read(WMS + "?" + urlencode(params), ("text/html",), 8192)
            value = parse_indices(raw.decode("utf-8"))["fwi"]
            record = DayEvidence(
                float(lon),
                float(lat),
                day,
                value,
                self.clock().isoformat(),
                hashlib.sha256(raw).hexdigest(),
            )
            result = ("time_unverified", record)
        except SOURCE_ERRORS:
            pass
        finally:
            with self.lock:
                self.pending.remove(key)
                expiry = self.clock() + (POINT_TTL if result[1] else timedelta(minutes=1))
                self.cache[key] = (expiry, result)
                self.cache.move_to_end(key)
                if len(self.cache) > 512:
                    self.cache.popitem(last=False)
        return result

    def _submit(self, key, now):
        with self.lock:
            hit = self.cache.get(key)
            if hit and now < hit[0]:
                return hit[1]
            while self.attempts and now - self.attempts[0] >= timedelta(days=1):
                self.attempts.popleft()
            if (
                key in self.pending
                or len(self.pending) >= 18
                or len(self.attempts) >= 700
                or sum(now - t < timedelta(minutes=1) for t in self.attempts) >= 35
            ):
                return ("busy", None)
            self.pending.add(key)
            self.attempts.append(now)
            return self.workers.submit(self._point, key)

    def plan(self, locations, longitude, latitude, start, count):
        now = self.clock()
        empty = ForestPlanner(locations, [])
        initial = empty.plan(longitude, latitude, start, count, now_utc=now.isoformat())
        if not initial["days"]:
            return initial
        # The WMS TIME axis is UTC. In Türkiye midnight precedes the UTC rollover.
        last = now.astimezone(UTC).date() + timedelta(days=8)
        dates = self._dates(now) if date.fromisoformat(start) <= last else set()
        jobs = {}
        for row in initial["days"]:
            day = row["requested_day"]
            if dates is None:
                jobs[day] = ("catalog_unavailable", None)
            elif day not in dates or date.fromisoformat(day) > last:
                jobs[day] = ("not_listed", None)
            else:
                jobs[day] = self._submit((*point_key(longitude, latitude), day), now)
        results = {
            day: job if isinstance(job, tuple) else job.result() for day, job in jobs.items()
        }
        evidence = [row for _, row in results.values() if row is not None]
        # A complete point reply only proves access. Forecast run, publication and day
        # mapping must still pass the original DayEvidence checks independently.
        finished = self.clock()
        if finished.astimezone(ZONE).date() != now.astimezone(ZONE).date():
            raise ValueError("calendar_changed_during_request")
        plan = ForestPlanner(locations, evidence).plan(
            longitude, latitude, start, count, now_utc=finished.isoformat()
        )
        for row in plan["days"]:
            lookup, record = results[row["requested_day"]]
            source = row["source"]
            source["lookup"] = lookup
            # The optional numeric view is separate from source_verified. The
            # published schedule cannot identify a specific response's run.
            if (
                lookup == "time_unverified"
                and record is not None
                and source["provider_day"] == row["requested_day"]
                and timedelta(0)
                <= finished - datetime.fromisoformat(record.retrieved_at_utc)
                < POINT_TTL
            ):
                source["time_basis"] = "UTC"
                source["dated_fwi"] = record.fwi
        return plan
