"""Synthetic consumer-plan checks; fabricated proofs are never real source admission."""

import json
from dataclasses import replace

import pytest
from shapely.geometry import box, mapping

from wildfire_risk_prediction.forest_planner import DayEvidence, ForestPlanner, LocationIndex

NOW = "2026-12-09T17:00:00Z"


def feature(grid, geometry):
    return {"properties": {"grid_id": grid}, "geometry": mapping(geometry)}


@pytest.fixture
def index():
    return LocationIndex(
        [feature("A", box(28, 37, 29, 38)), feature("B", box(29, 37, 30, 38))], {"A", "B"}
    )


def evidence(day="2026-12-10", fwi=4, **changes):
    # Entirely synthetic admission for testing the future trusted-adapter path.
    row = DayEvidence(
        longitude=28.3,
        latitude=37.1,
        provider_day=day,
        fwi=fwi,
        retrieved_at_utc="2026-12-09T16:00:00Z",
        response_sha256="a" * 64,
        provider_run_utc="2026-12-09T00:00:00Z",
        publication_utc="2026-12-09T12:00:00Z",
        day_mapping_evidence_sha256="b" * 64,
        freshness_evidence_sha256="c" * 64,
        freshness_valid_until_utc="2026-12-10T00:00:00Z",
        freshness_verified=True,
        source_protocol_admitted=True,
    )
    return replace(row, **changes)


def test_location_is_not_snapped_and_boundary_retains_both_cells(index):
    assert index.resolve(28.3, 37.1)["unique_monthly_cell"] == "A"
    outside = index.resolve(30.00001, 37.1)
    assert outside["state"] == "outside_supported_area" and outside["grid_ids"] == []
    boundary = index.resolve(29, 37.5)
    assert boundary["grid_ids"] == ["A", "B"] and boundary["unique_monthly_cell"] is None


def test_excluded_or_missing_cells_are_not_silently_added():
    features = [feature("A", box(28, 37, 29, 38)), feature("B", box(29, 37, 30, 38))]
    assert LocationIndex(features, {"A"}).resolve(29.5, 37.5)["state"] == "outside_supported_area"
    with pytest.raises(ValueError, match="missing"):
        LocationIndex(features, {"C"})
    with pytest.raises(ValueError, match="duplicate"):
        LocationIndex(features + [features[0]], {"A"})


@pytest.mark.parametrize("lon,lat", [(True, 37), (28, float("nan")), (181, 37), (28, -91)])
def test_bad_coordinates_are_rejected(index, lon, lat):
    with pytest.raises(ValueError):
        index.resolve(lon, lat)


def test_real_zero_and_six_class_peak_for_complete_synthetic_period(index):
    planner = ForestPlanner(index, [evidence(fwi=0), evidence("2026-12-11", 71)])
    result = planner.plan(28.3, 37.1, "2026-12-10", 2, now_utc=NOW)
    assert [d["danger_class"] for d in result["days"]] == ["low", "very_extreme"]
    assert result["period_summary"]["peak_class"] == "very_extreme"
    assert result["weekly_fire_probability"] is None


def test_incomplete_period_never_gets_a_low_weekly_summary(index):
    result = ForestPlanner(index, [evidence()]).plan(28.3, 37.1, "2026-12-10", 7, now_utc=NOW)
    assert result["period_summary"]["verified_days"] == 1
    assert result["period_summary"]["unknown_days"] == 6
    assert result["period_summary"]["peak_class"] is None
    assert result["days"][1]["tone"] == "neutral_gray"


@pytest.mark.parametrize(
    "change,reason",
    [
        ({"source_protocol_admitted": False}, "source_protocol_not_admitted"),
        ({"source_protocol_admitted": "false"}, "source_protocol_not_admitted"),
        ({"freshness_verified": False}, "freshness_unverified"),
        ({"freshness_verified": "false"}, "freshness_unverified"),
        ({"freshness_evidence_sha256": None}, "freshness_unverified"),
        ({"day_mapping_evidence_sha256": None}, "provider_day_semantics_unverified"),
        ({"provider_run_utc": None}, "provider_run_or_publication_unknown"),
        ({"publication_utc": "2026-12-09T18:00:00Z"}, "source_chronology_invalid"),
        ({"retrieved_at_utc": "2026-12-09T18:00:00Z"}, "retrieved_after_request"),
        ({"response_sha256": "unproven"}, "response_identity_missing"),
        ({"freshness_valid_until_utc": None}, "freshness_evidence_expiry_unknown"),
        ({"freshness_valid_until_utc": NOW}, "freshness_evidence_expired_or_invalid"),
    ],
)
def test_unverified_source_never_produces_coloured_danger(index, change, reason):
    result = ForestPlanner(index, [evidence(**change)]).plan(
        28.3, 37.1, "2026-12-10", 1, now_utc=NOW
    )
    day = result["days"][0]
    assert day["tone"] == "neutral_gray" and day["danger_class"] is None
    assert reason in day["unavailable_reasons"]


def test_nearby_point_same_cell_does_not_reuse_another_points_weather(index):
    result = ForestPlanner(index, [evidence()]).plan(28.301, 37.1, "2026-12-10", 1, now_utc=NOW)
    assert result["days"][0]["state"] == "unavailable"
    assert "no_exact_point_day_evidence" in result["days"][0]["unavailable_reasons"]


def test_conflicting_responses_are_not_chosen_by_order(index):
    result = ForestPlanner(index, [evidence(), evidence(fwi=71)]).plan(
        28.3, 37.1, "2026-12-10", 1, now_utc=NOW
    )
    assert result["days"][0]["unavailable_reasons"] == ["conflicting_source_records"]


def test_civil_day_uses_Turkey_timezone_and_count_is_not_a_horizon_guarantee(index):
    planner = ForestPlanner(index, [])
    with pytest.raises(ValueError, match="today_or_future"):
        planner.plan(28.3, 37.1, "2026-12-09", 1, now_utc="2026-12-09T22:00:00Z")
    result = planner.plan(28.3, 37.1, "2027-01-15", 1, now_utc=NOW)
    assert result["days"][0]["state"] == "unavailable"
    for count in (True, 0, 10):
        with pytest.raises(ValueError):
            planner.plan(28.3, 37.1, "2026-12-10", count, now_utc=NOW)


def test_public_response_contains_no_research_values_and_keeps_monthly_separate(index):
    monthly = dict(
        grid_id="A",
        reference_cutoff_utc="2026-11-29T00:00:00Z",
        target_window_start_utc="2026-11-29T00:00:00Z",
        target_endpoint_utc="2026-12-29T00:00:00Z",
        production_admission=False,
        experimental_predicted_future_30d_ndmi=0.24157285,
    )
    result = ForestPlanner(index, [evidence()], monthly).plan(
        28.3, 37.1, "2026-12-10", 1, now_utc=NOW
    )
    assert result["days"][0]["danger_class"] == "low"
    text = json.dumps(result)
    for forbidden in ("0.24157285", "grid_id", "temperature_mean_c", "source_fwi", "mae"):
        assert forbidden not in text
    assert result["monthly_context"]["state"] == "not_admitted"
    assert result["production_admission"] is False
