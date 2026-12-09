"""Boundary and missing/freshness safeguards, without live forecast claims."""

import pytest

from wildfire_risk_prediction.fire_danger_presentation import (
    danger_presentation,
    source_fwi_band,
)


@pytest.mark.parametrize(
    "value,expected",
    [
        (0.0, "low"),
        (11.199, "low"),
        (11.2, "moderate"),
        (21.299, "moderate"),
        (21.3, "high"),
        (37.999, "high"),
        (38.0, "very_high"),
        (49.999, "very_high"),
        (50.0, "extreme"),
        (70.0, "extreme"),
        (70.001, "very_extreme"),
    ],
)
def test_six_source_bands_and_explicit_boundary_convention(value, expected):
    assert source_fwi_band(value) == expected


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf"), "3.8", True])
def test_invalid_values_are_never_low(value):
    with pytest.raises(ValueError):
        source_fwi_band(value)


def test_true_zero_is_low_only_with_verified_source_state():
    verified = danger_presentation(0, source_state="verified")
    assert verified["display_band"] == "low"
    unknown = danger_presentation(0, source_state="freshness_unknown")
    assert unknown["display_band"] is None and unknown["display_tone"] == "neutral_gray"
    assert unknown["source_fwi"] == 0


def test_missing_source_does_not_get_a_low_class():
    result = danger_presentation(None, source_state="unavailable")
    assert result["state"] == "unavailable" and result["display_band"] is None
    assert result["source_fwi"] is None and result["display_tone"] == "neutral_gray"


def test_source_state_is_required_and_cannot_hide_a_value():
    for value, state in [(0, "unavailable"), (3, "assumed_recent")]:
        with pytest.raises(ValueError):
            danger_presentation(value, source_state=state)
