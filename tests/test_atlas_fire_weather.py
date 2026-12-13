"""Synthetic traffic checks for the daily calendar. No remote requests."""

import json
from contextlib import closing
from datetime import UTC, datetime, timedelta
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlsplit

import pytest
from shapely.geometry import box, mapping

from scripts.web.serve_forest_planner import handler_for
from wildfire_risk_prediction.atlas_fire_weather import (
    CATALOG,
    WMS,
    AtlasFireWeather,
    listed_dates,
)
from wildfire_risk_prediction.fire_weather_service import LABELS
from wildfire_risk_prediction.forest_planner import DayEvidence, ForestPlanner, LocationIndex

DAY = "2026-12-13"
NOW = datetime(2026, 12, 13, 10, tzinfo=UTC)
XML = b"""<Capabilities><Contents><Layer><Identifier>ecmwf.fwi</Identifier>
<Dimension><Identifier>time</Identifier><Value>2026-12-13</Value>
<Value>2026-12-14</Value></Dimension></Layer></Contents></Capabilities>"""
BODY = (
    "<table>" + "".join(f"<tr><td>{name}</td><td>0</td></tr>" for name in LABELS) + "</table>"
).encode()


@pytest.fixture
def locations():
    return LocationIndex(
        [
            {
                "properties": {"grid_id": "A"},
                "geometry": mapping(box(28, 37, 29, 38)),
            }
        ],
        {"A"},
    )


def test_live_values_require_time_proof_and_never_leak_raw_indices(locations):
    calls = []

    def read(url, allowed, cap):
        calls.append(url)
        if url == CATALOG:
            return XML
        assert url.startswith(WMS + "?") and cap == 8192
        params = parse_qs(urlsplit(url).query)
        assert params["BBOX"] == ["28.200000,37.000000,28.400000,37.200000"]
        return BODY if params["TIME"] == [DAY] else b"<html>unavailable</html>"

    with closing(AtlasFireWeather(read, lambda: NOW)) as svc:
        result = svc.plan(locations, 28.3, 37.1, DAY, 3)
        assert len(calls) == 3
        assert [d["source"]["lookup"] for d in result["days"]] == [
            "time_unverified",
            "source_unavailable",
            "not_listed",
        ]
        assert result["days"][0]["source"]["retrieved_at_utc"] == NOW.isoformat()
        assert all(d["danger_class"] is None for d in result["days"])
        assert result["period_summary"]["peak_class"] is None
        assert "source_fwi" not in json.dumps(result)
        assert svc.plan(locations, 28.3, 37.1, DAY, 3) == result
        assert len(calls) == 3


def test_expired_cache_failure_does_not_reuse_success_or_neighbour(locations):
    now, calls = [NOW], []

    def read(url, allowed, cap):
        if url == CATALOG:
            return XML
        calls.append(url)
        if len(calls) > 1:
            raise TimeoutError
        return BODY

    with closing(AtlasFireWeather(read, lambda: now[0])) as svc:

        def state(lon):
            return svc.plan(locations, lon, 37.1, DAY, 1)["days"][0]["state"]

        assert state(28.3) == "freshness_unknown"
        assert state(28.300001) == "unavailable"
        assert state(28.3) == "freshness_unknown"
        now[0] += timedelta(minutes=15)
        assert state(28.3) == "unavailable"
        assert len(calls) == 3


def test_outside_invalid_and_distant_dates_make_no_network_call(locations):
    with closing(AtlasFireWeather(lambda *_: pytest.fail("unexpected call"), lambda: NOW)) as svc:
        assert not svc.plan(locations, 27, 37, DAY, 1)["days"]
        with pytest.raises(ValueError):
            svc.plan(locations, 28.3, 37.1, DAY, 10)
        with pytest.raises(ValueError):
            svc.plan(locations, 28.3, 37.1, "2026-12-12", 1)
        result = svc.plan(locations, 28.3, 37.1, "2027-01-01", 1)
        assert result["days"][0]["state"] == "unavailable"


@pytest.mark.parametrize(
    "body",
    [
        XML.replace(b"ecmwf.fwi", b"other"),
        XML.replace(b"time", b"run"),
        XML.replace(b"2026-12-13", b"2026-12-32"),
        b"<!DOCTYPE a>" + XML,
    ],
)
def test_invalid_catalog_disables_remote_points(locations, body):
    with pytest.raises(ValueError):
        listed_dates(body)
    with closing(AtlasFireWeather(lambda *_: body, lambda: NOW)) as svc:
        result = svc.plan(locations, 28.3, 37.1, DAY, 1)
        assert result["days"][0]["source"]["lookup"] == "catalog_unavailable"
        assert not svc.attempts


def test_rate_limit_never_returns_a_class(locations):
    with closing(AtlasFireWeather(lambda *_: XML, lambda: NOW)) as svc:
        svc.attempts.extend([NOW] * 35)
        day = svc.plan(locations, 28.3, 37.1, DAY, 1)["days"][0]
        assert day["source"]["lookup"] == "busy"
        assert day["danger_class"] is None


def test_live_endpoint_rejects_external_or_forged_data_and_ignores_archive(locations):
    archived = DayEvidence(28.3, 37.1, DAY, 42, NOW.isoformat(), "a" * 64)
    planner = ForestPlanner(locations, [archived])
    calls = []

    def offline(url, *_):
        calls.append(url)
        raise TimeoutError

    with closing(AtlasFireWeather(offline, lambda: NOW)) as svc:
        handler = handler_for(planner, None, {}, None, svc)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
            thread.start()
            path = f"/api/fire-weather?longitude=28.3&latitude=37.1&start={DAY}&days=1"

            def get(url, **headers):
                with closing(HTTPConnection(*server.server_address, timeout=3)) as conn:
                    conn.request("GET", url, headers=headers)
                    reply = conn.getresponse()
                    return reply.status, reply.read()

            try:
                assert get(path, **{"Sec-Fetch-Site": "cross-site"})[0] == 403
                assert get(path + "&danger_class=low")[0] == 400
                assert get(path.replace("28.3", "nan"))[0] == 400
                assert not calls
                status, data = get(path)
                assert status == 200 and calls == [CATALOG]
                day = json.loads(data)["days"][0]
                assert day["source"]["lookup"] == "catalog_unavailable"
                assert day["source"]["retrieved_at_utc"] is None
                assert day["danger_class"] is None
            finally:
                server.shutdown()
                thread.join(timeout=3)
