"""The second source has an independent identity and includes all preceding costs."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from wildfire_risk_prediction.public_road_archive_2022 import (
    CHUNK,
    ETAG,
    SIZE,
    prior_received_bytes,
    validate_range,
)

ROOT = Path(__file__).resolve().parents[1]


def test_2022_range_identity_is_distinct_from_2018():
    response = SimpleNamespace(
        status=206,
        headers={"Content-Range": f"bytes 0-99/{SIZE}", "Content-Length": "100", "ETag": ETAG},
    )
    validate_range(response, 0, 99)
    response.headers["ETag"] = '"ca56129-561c01e44e540"'
    with pytest.raises(ValueError):
        validate_range(response, 0, 99)


def test_previous_costs_and_maximum_new_reservations_fit_768_mib():
    names = [
        "road_regional_download_v1/20261208T202111Z_84fdfc1b",
        "road_regional_diagnostic_v2/20261208T202843Z_d5733cd4",
        "road_tiled_download_v1/20261208T223007Z_e3b10662",
        "public_road_archive_download_v1/20261208T224515Z_81bfe1d7",
    ]
    if not (ROOT / "outputs/reports/dataset" / names[0] / "state.json").is_file():
        pytest.skip("Local road transfer receipts required")
    states = [
        json.loads(
            (ROOT / "outputs/reports/dataset" / name / "state.json").read_text(encoding="utf-8")
        )
        for name in names
    ]
    prior = prior_received_bytes(states)
    assert prior == 256_108_985
    assert prior + 64 * (CHUNK + 1) + 1024**2 <= 768 * 1024**2
