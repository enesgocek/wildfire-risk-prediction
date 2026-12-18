from datetime import UTC, datetime, timedelta
from http.client import IncompleteRead

import pytest

from wildfire_risk_prediction.atlas_weather import UNITS, AtlasWeather, read_daily_weather, run_for

RUN = datetime(2026, 12, 9, 12, tzinfo=UTC)
NOW = datetime(2026, 12, 9, 22, tzinfo=UTC)
POINT = (28.3, 37.1)
DAY = "2026-12-10"


def response():
    return {
        "utc_offset_seconds": 0,
        "longitude": 28.29,
        "latitude": 37.08,
        "hourly_units": UNITS.copy(),
        "hourly": {
            "time": [(RUN + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(44)],
            "temperature_2m": list(range(44)),
            "relative_humidity_2m": [66] * 44,
            "wind_speed_10m": [9] * 44,
        },
    }


def test_weather_is_grouped_by_istanbul_dates_not_utc():
    data = read_daily_weather(response(), RUN, *POINT)
    assert data[DAY] == {
        "temperature_min_c": 9,
        "temperature_max_c": 32,
        "humidity_min_pct": 66,
        "wind_max_kmh": 9,
        "precipitation_mm": None,
        "hours": 24,
        "first_hour": "00:00",
        "last_hour": "23:00",
    }
    assert data["2026-12-11"]["hours"] == 11


def test_midnight_precipitation_ends_the_previous_day_and_missing_is_not_zero():
    raw = response()
    raw["hourly_units"]["precipitation"] = "mm"
    rain = raw["hourly"]["precipitation"] = [None] + [0.0] * 43
    rain[9] = 13.0  # ending at 10 December 00:00 Turkey time
    rain[10] = 0.5
    rain[33] = 2.0  # ending at 11 December 00:00 Turkey time
    data = read_daily_weather(raw, RUN, *POINT)
    assert data[DAY]["precipitation_mm"] == pytest.approx(2.5)
    assert data["2026-12-11"]["precipitation_mm"] is None
    rain[22] = None
    assert read_daily_weather(raw, RUN, *POINT)[DAY]["precipitation_mm"] is None


@pytest.mark.parametrize(
    "field,value",
    [
        ("utc_offset_seconds", 10800),
        ("hourly_units", None),
        ("hourly", None),
        ("longitude", 26.0),
        ("hourly_units", {"temperature_2m": "°F"}),
    ],
)
def test_weather_rejects_displaced_or_wrong_unit_data(field, value):
    with pytest.raises(ValueError):
        read_daily_weather(response() | {field: value}, RUN, *POINT)


def test_weather_does_not_use_another_run_or_fill_missing_hours():
    raw = response()
    with pytest.raises(ValueError):
        read_daily_weather(raw, RUN - timedelta(hours=6), *POINT)
    raw["hourly"]["relative_humidity_2m"][10] = None
    data = read_daily_weather(raw, RUN, *POINT)
    assert DAY not in data
    assert "2026-12-11" in data
    raw["hourly"]["time"][10] = raw["hourly"]["time"][11]
    with pytest.raises(ValueError):
        read_daily_weather(raw, RUN, *POINT)


def test_weather_caches_one_run_and_does_not_fetch_outside_coverage():
    calls = []

    def fetch(longitude, latitude, run):
        calls.append((longitude, latitude, run))
        return read_daily_weather(response(), run, *POINT)

    service = AtlasWeather(fetch)
    assert run_for(NOW) == RUN
    assert service.for_days(*POINT, [], NOW) == {"state": "outside"}
    assert service.for_days(*POINT, ["2027-01-01"], NOW) == {"state": "unavailable"}
    first = service.for_days(*POINT, [DAY], NOW)
    second = service.for_days(*POINT, ["2026-12-11"], NOW)
    assert calls == [("28.300000", "37.100000", RUN)]
    assert list(first["days"]) == [DAY]
    assert list(second["days"]) == ["2026-12-11"]


def test_bad_weather_response_fails_closed_and_is_not_retried_immediately():
    calls = []

    def fetch(*args):
        calls.append(args)
        raise ValueError("unexpected response")

    service = AtlasWeather(fetch)
    for _ in range(2):
        assert service.for_days(*POINT, [DAY], NOW) == {"state": "unavailable"}
    assert len(calls) == 1


def test_weather_limits_new_location_requests():
    service = AtlasWeather(lambda *_: {DAY: {}})
    for i in range(20):
        assert service.for_days(28.3 + i * 0.001, 37.1, [DAY], NOW)["state"] == "available"
    assert service.for_days(28.4, 37.1, [DAY], NOW) == {"state": "busy"}


def test_incomplete_response_releases_slot_and_allows_retry():
    attempts = iter([False, True])

    def fetch(*_):
        if not next(attempts):
            raise IncompleteRead(b"")
        return {DAY: {}}

    service = AtlasWeather(fetch)
    assert service.for_days(*POINT, [DAY], NOW) == {"state": "unavailable"}
    assert service.for_days(*POINT, [DAY], NOW + timedelta(minutes=2))["state"] == "available"


@pytest.mark.parametrize("full", [True, False])
def test_short_cycle_uses_only_a_complete_prior_cycle(full):
    now = NOW + timedelta(hours=6)
    latest = run_for(now)
    assert latest.hour == 18
    days = ["2026-12-10", "2026-12-11"]
    calls = []

    def fetch(lon, lat, run):
        calls.append(run)
        if run == latest:
            return {days[0]: {"hours": 23}}
        return {day: {"hours": 24} for day in (days if full else days[1:])}

    service = AtlasWeather(fetch)
    result = service.for_days(*POINT, days, now)
    assert result["run_utc"] == (RUN if full else latest).isoformat()
    assert result["days"][days[0]]["hours"] == (24 if full else 23)
    assert (days[1] in result["days"]) == full
    assert service.for_days(*POINT, days, now) == result
    assert calls == [latest, RUN]
