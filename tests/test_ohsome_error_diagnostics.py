import io
import json
from urllib.error import HTTPError

import pytest

from wildfire_risk_prediction.ohsome_error_diagnostics import safe_error_metadata


@pytest.mark.parametrize(
    "message,signal",
    [
        ("Quota Exceeded", "quota_exceeded"),
        ("Access to this API has been disallowed", "access_disallowed"),
        ("Invalid API key", "invalid_key"),
        ("Key expired", "expired_or_revoked"),
    ],
)
def test_allowlisted_signal_does_not_keep_body_or_credentials(message, signal):
    secret = "unit-test-dummy-credential"
    payload = json.dumps({"error": {"code": 2004, "message": message}, "echo": secret}).encode()
    error = HTTPError(
        "https://example.org",
        403,
        "Forbidden",
        {
            "x-ratelimit-remaining": "249",
            "x-ratelimit-reset": secret,
        },
        io.BytesIO(payload),
    )
    result = safe_error_metadata(error)
    assert result["message_category_signals"] == [signal]
    assert result["numeric_quota_headers"] == {"x-ratelimit-remaining": 249}
    assert result["provider_numeric_error_code"] == 2004
    assert secret not in json.dumps(result) and message not in json.dumps(result)


def test_unknown_error_is_unknown_not_assumed_quota():
    error = HTTPError("https://example.org", 403, "Forbidden", {}, io.BytesIO(b"unrecognized"))
    result = safe_error_metadata(error)
    assert result["unclassified"] and result["message_category_signals"] == []


def test_error_read_is_bounded():
    error = HTTPError("https://example.org", 403, "Forbidden", {}, io.BytesIO(b"x" * 10000))
    result = safe_error_metadata(error)
    assert result["error_body_exceeded_prefix"] is True
    assert result["provider_numeric_error_code"] is None
