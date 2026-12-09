"""Synthetic WMS HTML and coordinate controls; no network or model execution."""

import pytest

from wildfire_risk_prediction.fire_weather_service import LABELS, parse_indices, point_parameters


def html(overrides=None):
    values = {name: "1.5" for name in LABELS.values()}
    values.update(overrides or {})
    return (
        "<table>"
        + "".join(
            f"<tr><td>{label}</td><td>{values[name]}</td></tr>" for label, name in LABELS.items()
        )
        + "</table>"
    )


def test_real_zero_is_distinct_from_missing_and_negative_anomaly_is_valid():
    parsed = parse_indices(html({"fwi": "0", "anomaly": "-2.5"}))
    assert parsed["fwi"] == 0 and parsed["anomaly"] == -2.5


@pytest.mark.parametrize("value", ["[FWI]", "", "NaN", "Inf", "-1"])
def test_missing_placeholder_and_bad_fwi_never_become_zero(value):
    with pytest.raises(ValueError):
        parse_indices(html({"fwi": value}))


def test_empty_reply_and_duplicate_fields_fail():
    for text in ("GetFeatureInfo results: Feature 0", html() + html()):
        with pytest.raises(ValueError):
            parse_indices(text)


def test_point_axis_order_centre_and_requested_date():
    params = point_parameters(28.3, 37.1, "2026-12-10")
    assert params["BBOX"] == "28.200000,37.000000,28.400000,37.200000"
    assert params["X"] == params["Y"] == 50
    assert params["WIDTH"] == params["HEIGHT"] == 101
    assert params["TIME"] == "2026-12-10"
    assert params["VERSION"] == "1.1.1"


def test_bad_coordinates_fail():
    with pytest.raises(ValueError):
        point_parameters(float("nan"), 37.1, "2026-12-10")
