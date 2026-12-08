import copy
import json

import pytest

from wildfire_risk_prediction.ohsome_controls import (
    API,
    NoRedirect,
    validate_payload,
    validate_plan,
)


@pytest.fixture
def plan():
    return {
        "new_requests_max": 1,
        "total_bytes_max": 2097152,
        "deadline_seconds": 600,
        "socket_timeout_seconds": 30,
        "queries": [
            {
                "id": "one_test",
                "kind": "json",
                "endpoint": API + "/stats/features/length.json",
                "response_bytes_max": 32768,
                "body": {
                    "aoi": [28.5, 36.9, 28.55, 36.95],
                    "time": "2017-12-31T00:00:00Z",
                    "clip": True,
                    "filter": "highway=* and geometry:line",
                },
            }
        ],
    }


def test_diagnostic_plan_admitted_but_not_feature(plan):
    validate_plan(plan)


def test_13_queries_allowed_and_14_rejected(plan):
    original = copy.deepcopy(plan["queries"][0])
    plan["queries"] = [copy.deepcopy(original) for _ in range(13)]
    for i, query in enumerate(plan["queries"]):
        query["id"] = f"control_{i}"
    plan["new_requests_max"] = 13
    validate_plan(plan)
    extra = copy.deepcopy(original)
    extra["id"] = "control_14"
    plan["queries"].append(extra)
    plan["new_requests_max"] = 14
    with pytest.raises(ValueError, match="count"):
        validate_plan(plan)


@pytest.mark.parametrize(
    "change",
    ["host", "year", "clip", "global_aoi", "budget", "timeout", "filter", "path", "duplicate"],
)
def test_plan_limits_fail_closed(plan, change):
    query = plan["queries"][0]
    if change == "host":
        query["endpoint"] = "https://example.org/secret"
    elif change == "year":
        query["body"]["time"] = "2025-01-01T00:00:00Z"
    elif change == "clip":
        query["body"]["clip"] = False
    elif change == "global_aoi":
        query["body"]["aoi"] = [-180, -80, 180, 80]
    elif change == "budget":
        query["response_bytes_max"] = 1_000_000
    elif change == "timeout":
        plan["socket_timeout_seconds"] = 900
    elif change == "filter":
        query["body"]["filter"] = "building=*"
    elif change == "path":
        query["id"] = "../escape"
    else:
        plan["queries"].append(copy.deepcopy(query))
        plan["new_requests_max"] = 2
    with pytest.raises(ValueError):
        validate_plan(plan)


def payload(value=0, when="2017-12-31T00:00:00Z"):
    return json.dumps(
        {
            "apiVersion": "2.1.3",
            "attribution": {"text": "OpenStreetMap contributors"},
            "result": {"timestamp": [when], "value": [value]},
        }
    ).encode()


@pytest.mark.parametrize("value", [0, 123.4])
def test_valid_measurement_keeps_admission_false(plan, value):
    result = validate_payload(payload(value), plan["queries"][0], "unit-test-dummy-secret")
    assert result == {"received_raw_length": value, "unit_and_coverage_admitted": False}


@pytest.mark.parametrize("value", [-1, True, "100", float("nan"), float("inf")])
def test_invalid_values_rejected(plan, value):
    with pytest.raises(ValueError):
        validate_payload(payload(value), plan["queries"][0], "unit-test-dummy-secret")


def test_wrong_time_and_column_lengths_rejected(plan):
    query = plan["queries"][0]
    with pytest.raises(ValueError, match="Timestamp"):
        validate_payload(payload(1, "2022-01-01T00:00:00Z"), query, "dummy-secret")
    parsed = json.loads(payload())
    parsed["result"]["timestamp"] *= 2
    with pytest.raises(ValueError, match="one point"):
        validate_payload(json.dumps(parsed).encode(), query, "dummy-secret")


def test_echoed_credentials_even_json_escaped_never_saved(plan):
    query = plan["queries"][0]
    for encoded in [b'{"echo":"dummy-secret"}', b'{"echo":"\\u0064ummy-secret"}']:
        with pytest.raises(ValueError, match="[Cc]redential"):
            validate_payload(encoded, query, "dummy-secret")


def test_byte_limit_and_html_in_parquet_rejected(plan):
    query = plan["queries"][0]
    with pytest.raises(ValueError, match="byte budget"):
        validate_payload(b"x" * 32769, query, "dummy-secret")
    query["kind"] = "parquet"
    with pytest.raises(ValueError, match="Parquet"):
        validate_payload(b"<html>sign in</html>", query, "dummy-secret")
    result = validate_payload(b"PAR1example-bytesPAR1", query, "dummy-secret")
    assert result == {"parquet_bytes_received_not_geometric_acceptance": True}


def test_redirect_never_forwards_key():
    assert NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.org") is None
