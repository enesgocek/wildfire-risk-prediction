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


def test_atlas_profile_coverage_and_additive_explanations(release):
    _, profiles, cells = release
    assert all(p["grid"] == key and min(p["roads"], p["edge"]) >= 0 for key, p in profiles.items())
    records = [p["seasons"] for p in profiles.values() if p["seasons"]]
    assert len(records) == 2389
    assert sum(bool(row["summer"]) for row in records) == 2386
    assert sum(bool(row["winter"]) for row in records) == 2192
    for row in records:
        for season in row.values():
            if season:
                assert -1 <= season["min"] <= season["max"] <= 1 and season["size"] > 0
    for cell in cells.values():
        example = cell["example"]
        data = example["explanation"]
        assert len(data["top"]) == len({key for key, _ in data["top"]}) == 4
        assert data["range"] == sorted(data["range"])
        assert set(data["years"]) <= set(range(2018, 2022))
        values = [val for _, val in data["top"]]
        assert values == sorted(values, key=abs, reverse=True)
        result = example["past_ndmi"] + data["bias"] + data["rest"] + sum(values)
        assert result == pytest.approx(example["experimental_ndmi"], abs=1e-6)


def test_one_missing_example_does_not_block_other_provinces(release, monkeypatch):
    planner, profiles, cells = release
    subset = {key: c for key, c in cells.items() if c["point"]["name"] != "Muğla"}
    monkeypatch.setattr(presentation, "load_bundle", lambda: (planner, profiles, subset))
    at = max(utc(cell["example"]["target_end_utc"]) for cell in cells.values())
    assert len(presentation.snapshot(at)["cells"]) == 3


def test_static_presentation_keeps_profiles_without_live_sources(release):
    _, _, cells = release
    latest = max(utc(cell["example"]["target_end_utc"]) for cell in cells.values())
    data = presentation.snapshot(latest)
    assert len(data["grid"]) == 2889
    for row in data["cells"]:
        grid = row["point"]["grid"]
        assert row["landscape"] == data["grid"][grid][1]
        assert row["monthly"]["explanation"] == cells[grid]["example"]["explanation"]
    html = presentation.standalone_html(data)
    assert "connect-src 'none'" in html
    assert "<script src=" not in html
    assert "window.atlasInsights" in html and "var qrcode" in html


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
            connection = HTTPConnection(*server.server_address, timeout=10)
            try:
                connection.request("GET", "/grid.json")
                grid = json.loads(connection.getresponse().read())
                assert set(grid) == {key for key, row in profiles.items() if row["seasons"]}
                assert all(g["type"] in {"Polygon", "MultiPolygon"} for g in grid.values())
            finally:
                connection.close()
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
                    archive = url.replace("/api/context", "/api/archive-context").replace(
                        str(day), "2022-06-09"
                    )
                    connection.request("GET", archive)
                    archived = connection.getresponse()
                    assert archived.status == 200
                    payload = json.loads(archived.read())
                    assert payload["monthly_context"]["archived"] is True
                    assert (
                        payload["monthly_context"]["experimental_ndmi"]
                        == (monthly["experimental_ndmi"])
                    )
                    assert "days" not in payload and "regional_fwi" not in payload
                finally:
                    connection.close()
        finally:
            server.shutdown()
            thread.join(5)
