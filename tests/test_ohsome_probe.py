import json
from types import SimpleNamespace

import pytest

from scripts.quality import run_ohsome_road_probe as probe
from scripts.quality.run_ohsome_road_probe import NoRedirect, validate_response


def payload(value=50, stamp="2017-12-31T00:00:00Z"):
    return json.dumps(
        {"apiVersion": "2.1.3", "result": {"timestamp": [stamp], "value": [value]}}
    ).encode()


def test_valid_zero_is_received_measurement_not_missing():
    assert validate_response(payload(0), "unit-test-dummy-not-real-secret") == 0


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf"), True, "50"])
def test_invalid_measurements_rejected(value):
    with pytest.raises(ValueError):
        validate_response(payload(value), "unit-test-dummy-not-real-secret")


def test_wrong_year_and_error_response_rejected():
    with pytest.raises(ValueError, match="timestamp"):
        validate_response(payload(stamp="2025-01-01T00:00:00Z"), "dummy-secret")
    with pytest.raises(ValueError, match="Unexpected"):
        validate_response(b'{"error":"no access"}', "dummy-secret")


def test_echoed_credential_rejected_before_persistence():
    with pytest.raises(ValueError, match="credential"):
        validate_response(b'{"echo":"dummy-test-secret"}', "dummy-test-secret")


def test_redirect_never_forwards_authorization():
    assert NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.org/") is None


def test_noninteractive_input_rejected_before_secret_prompt(monkeypatch):
    monkeypatch.setattr(probe.sys, "stdin", SimpleNamespace(isatty=lambda: False))
    monkeypatch.setattr(probe.getpass, "getpass", lambda *_: pytest.fail("must not prompt"))
    with pytest.raises(ValueError, match="interactive terminal"):
        probe.prompt_key()
