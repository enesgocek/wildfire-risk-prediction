"""Forecast publication boundaries, exact hours and precipitation interval support."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest

from wildfire_risk_prediction.forecast_inputs import (
    FIELDS,
    require_available_before_issue,
    stage_single_run,
)

ORIGIN = "2024-07-01T00:00:00+00:00"


@pytest.fixture
def payload():
    origin = datetime(2024, 7, 1, tzinfo=UTC)
    hourly = {k: [1.0] * 25 for k in FIELDS}
    hourly["precipitation"][0] = None
    hourly["time"] = [(origin + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(25)]
    return dict(utc_offset_seconds=0, hourly_units=dict(FIELDS), hourly=hourly)


def test_rain_uses_24_complete_intervals_not_null_initial_boundary(payload):
    result = stage_single_run(payload, initialization_utc=ORIGIN)
    assert result["window"]["rain_24h_complete"] is True
    assert result["window"]["forecast_rain_24h_mm"] == 24
    assert result["forecast_rows"][1]["precipitation_interval_start_utc"] == ORIGIN
    assert result["forecast_rows"][-1]["valid_time_utc"] == "2024-07-02T00:00:00+00:00"
    assert result["old_weather_model_v1_compatible"] is False
    assert result["operational_model_input_admitted"] is False


def test_missing_rain_hour_is_not_zero_filled(payload):
    payload["hourly"]["precipitation"][8] = None
    result = stage_single_run(payload, initialization_utc=ORIGIN)
    assert result["window"]["rain_24h_complete"] is False
    assert result["window"]["forecast_rain_24h_mm"] is None


def test_24_steps_do_not_supply_the_final_rain_interval(payload):
    for key in payload["hourly"]:
        payload["hourly"][key].pop()
    with pytest.raises(ValueError, match="25 exact"):
        stage_single_run(payload, initialization_utc=ORIGIN)


@pytest.mark.parametrize(
    "mutation", ["wrong_unit", "duplicate_hour", "nonzero_offset", "infinite", "offset_conflict"]
)
def test_bad_source_contract_is_rejected(payload, mutation):
    bad = deepcopy(payload)
    if mutation == "wrong_unit":
        bad["hourly_units"]["wind_speed_10m"] = "km/h"
    if mutation == "duplicate_hour":
        bad["hourly"]["time"][2] = bad["hourly"]["time"][1]
    if mutation == "nonzero_offset":
        bad["utc_offset_seconds"] = 10800
    if mutation == "infinite":
        bad["hourly"]["temperature_2m"][5] = float("inf")
    if mutation == "offset_conflict":
        bad["hourly"]["time"][0] += "+03:00"
    with pytest.raises(ValueError):
        stage_single_run(bad, initialization_utc=ORIGIN)


def test_initialization_is_not_invented_publication_evidence(payload):
    staged = stage_single_run(payload, initialization_utc=ORIGIN)
    with pytest.raises(ValueError, match="Publication evidence absent"):
        require_available_before_issue(staged, "2024-07-01T06:00:00+00:00")


def test_later_publication_cannot_be_used_in_an_earlier_forecast(payload):
    staged = stage_single_run(
        payload, initialization_utc=ORIGIN, available_at_utc="2024-07-01T04:00:00+00:00"
    )
    assert staged["availability_timestamp_supplied"] is True
    assert staged["availability_verified"] is False
    with pytest.raises(ValueError, match="Publication evidence absent"):
        require_available_before_issue(staged, "2024-07-01T06:00:00+00:00")
    # Synthetic evidence only: exercise chronology without admitting a real source.
    staged["availability_verified"] = True
    with pytest.raises(ValueError, match="not available"):
        require_available_before_issue(staged, "2024-07-01T03:00:00+00:00")
    assert require_available_before_issue(staged, "2024-07-01T04:00:00+00:00")
