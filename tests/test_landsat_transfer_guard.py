from datetime import UTC, datetime
from io import BytesIO

import pytest

from wildfire_risk_prediction.landsat_local_pilot import PilotStop
from wildfire_risk_prediction.landsat_transfer_guard import (
    GuardedBudgetHTTP,
    validate_raster_reply,
)


def headers(**changes):
    return {
        "Content-Type": "image/tiff",
        "Content-Length": "8",
        "Content-Range": "bytes 0-7/100",
        "ETag": '"v1"',
        **changes,
    }


@pytest.mark.parametrize("magic", [b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"])
def test_tiff_and_bigtiff_signatures(magic):
    identity = validate_raster_reply(
        magic + b"abcd", headers(), method="GET", requested_range="bytes=0-7"
    )
    assert identity["total"] == 100


@pytest.mark.parametrize("mime", ["text/html", "application/xhtml+xml", "application/json"])
def test_html_even_with_successful_range_headers_is_rejected(mime):
    with pytest.raises(PilotStop, match="nonbinary"):
        validate_raster_reply(
            b"<html>..",
            headers(**{"Content-Type": mime}),
            method="GET",
            requested_range="bytes=0-7",
        )


def test_mislabeled_html_is_rejected_by_magic():
    with pytest.raises(PilotStop, match="signature"):
        validate_raster_reply(b"<html>..", headers(), method="GET", requested_range="bytes=0-7")


@pytest.mark.parametrize("actual", ["bytes 0-6/100", "bytes 1-8/100", "bytes 0-7/*"])
def test_wrong_range_is_not_cached(actual):
    with pytest.raises(PilotStop, match="range"):
        validate_raster_reply(
            b"II*\x00abcd",
            headers(**{"Content-Range": actual}),
            method="GET",
            requested_range="bytes=0-7",
        )


def test_truncated_body_rejected():
    with pytest.raises(PilotStop, match="length"):
        validate_raster_reply(b"II*\x00", headers(), method="GET", requested_range="bytes=0-7")


def test_valid_eof_shortening_and_interior_bytes_do_not_need_magic():
    h = headers(**{"Content-Range": "bytes 92-99/100"})
    assert (
        validate_raster_reply(
            b"arbitrary",
            {**h, "Content-Length": "9", "Content-Range": "bytes 91-99/100"},
            method="GET",
            requested_range="bytes=91-120",
        )["total"]
        == 100
    )


@pytest.mark.parametrize(
    "prior",
    [
        {"total": 101},
        {"total": 100, "etag": '"v2"'},
        {"total": 100, "modified": "yesterday"},
    ],
)
def test_changed_object_fails(prior):
    with pytest.raises(PilotStop, match="changed"):
        validate_raster_reply(
            b"II*\x00abcd", headers(), method="GET", requested_range="bytes=0-7", prior=prior
        )


def test_html_head_fails_before_any_body_download():
    with pytest.raises(PilotStop, match="nonbinary"):
        validate_raster_reply(b"", headers(**{"Content-Type": "text/html"}), method="HEAD")


class Reply:
    status_code = 206

    def __init__(self, body):
        self.raw = BytesIO(body)
        self.headers = headers(
            **{
                "Content-Length": str(len(body)),
                "Content-Range": f"bytes 0-{len(body) - 1}/{len(body)}",
            }
        )

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


def test_rejection_counts_bytes_and_does_not_persist_credentials(tmp_path, monkeypatch):
    http = GuardedBudgetHTTP(
        {
            "original_probe_start_utc": datetime.now(UTC).isoformat(),
            "max_seconds": 30,
            "max_body_bytes": 1000,
            "max_requests": 10,
            "prior_probe_body_bytes": 100,
            "prior_probe_request_attempts": 2,
        },
        tmp_path,
    )
    payload = b"<html>private-do-not-save</html>"
    monkeypatch.setattr(http.session, "request", lambda *a, **kw: Reply(payload))
    with pytest.raises(PilotStop, match="signature"):
        http.get(
            "https://test.blob.core.windows.net/c/a.tif?sig=private-url",
            role="raster_range",
            headers={"Range": f"bytes=0-{len(payload) - 1}"},
            maximum=len(payload),
        )
    assert http.bytes == 100 + len(payload) and http.requests == 3
    for path in tmp_path.iterdir():
        assert b"private" not in path.read_bytes()
    assert not list(tmp_path.glob("*.bin"))
    # Subsequent GDAL requests cannot turn one rejection into an automatic retry loop.
    with pytest.raises(PilotStop, match="signature"):
        http.get("https://test.blob.core.windows.net/c/a.tif", role="raster_head", method="HEAD")
    assert http.requests == 3
