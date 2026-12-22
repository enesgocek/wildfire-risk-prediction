"""Offline smoke tests on the same assets available in a clean clone."""

import json
from datetime import UTC, datetime
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread

import pytest

from scripts.web import build_atlas_presentation as presentation
from scripts.web import serve_forest_planner as server_module
from scripts.web.atlas_bundle import load_bundle
from scripts.web.serve_forest_planner import handler_for
from wildfire_risk_prediction.atlas_monthly import utc
from wildfire_risk_prediction.atlas_monthly_cells import monthly_view
from wildfire_risk_prediction.atlas_weather import AtlasWeather


@pytest.fixture(scope="module")
def release():
    return load_bundle()


def test_all_cells_and_dated_points(release):
    planner, profiles, cells = release
    assert len(profiles) == 2889
    assert sorted(x["point"]["name"] for x in cells.values()) == [
        "Antalya",
        "Mersin",
        "Muğla",
        "İzmir",
    ]
    latest_end = max(utc(cell["example"]["target_end_utc"]) for cell in cells.values())
    for grid, cell in cells.items():
        p = cell["point"]
        loc = planner.locations.resolve(p["longitude"], p["latitude"])
        assert loc["unique_monthly_cell"] == grid
        issued = utc(cell["example"]["generated_utc"])
        end = utc(cell["example"]["target_end_utc"])
        _, monthly = monthly_view(loc, cells, issued)
        assert monthly["experimental_ndmi"] == cell["example"]["experimental_ndmi"]
        assert monthly_view(loc, cells, end)[1] is None
        assert monthly_view(loc, cells, latest_end) == ([], None)


def test_offline_archive_survives_expiry(release):
    _, _, cells = release
    for field in ("generated_utc", "target_end_utc"):
        at = max(utc(cell["example"][field]) for cell in cells.values())
        snapshot = presentation.snapshot(at)
        assert len(snapshot["cells"]) == 4
        assert all(row["monthly"]["archived"] for row in snapshot["cells"])


def test_one_missing_example_does_not_block_other_provinces(release, monkeypatch):
    planner, profiles, cells = release
    subset = {key: c for key, c in cells.items() if c["point"]["name"] != "Muğla"}
    monkeypatch.setattr(presentation, "load_bundle", lambda: (planner, profiles, subset))
    at = max(utc(cell["example"]["target_end_utc"]) for cell in cells.values())
    assert len(presentation.snapshot(at)["cells"]) == 3


def test_http_assets_and_context_without_research_archive(release, monkeypatch):
    planner, profiles, cells = release
    at = max(utc(cell["example"]["generated_utc"]) for cell in cells.values())

    class ReleaseClock(datetime):
        @classmethod
        def now(cls, tz=UTC):
            return at.astimezone(tz)

    monkeypatch.setattr(server_module, "datetime", ReleaseClock)
    handler = handler_for(planner, AtlasWeather(lambda *_: {}), profiles, cells, None)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for cell in cells.values():
                point = cell["point"]
                day = at.astimezone(presentation.ZoneInfo("Europe/Istanbul")).date()
                url = (
                    f"/api/context?longitude={point['longitude']}"
                    f"&latitude={point['latitude']}&days=7&start={day}"
                )
                connection = HTTPConnection(*server.server_address, timeout=5)
                try:
                    connection.request("GET", url)
                    res = connection.getresponse()
                    assert res.status == 200
                    data = json.loads(res.read())
                    assert data["landscape"]["state"] == "mapped"
                    assert len(data["days"]) == 7
                    monthly = data["monthly_context"]
                    assert monthly["reference_utc"] == cell["example"]["reference_utc"]
                    assert monthly["experimental_ndmi"] == cell["example"]["experimental_ndmi"]
                finally:
                    connection.close()
        finally:
            server.shutdown()
            thread.join(5)
