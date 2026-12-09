"""Read allowance tests for the one-off public metadata probe; no live requests."""

import importlib.util
import time
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "scripts/quality/probe_fire_weather_time_formats.py"
SPEC = importlib.util.spec_from_file_location("format_probe", SOURCE)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


class Raw(BytesIO):
    def read(self, count, decode_content=True):
        return super().read(count)


def test_announced_oversize_body_is_not_read():
    raw = Raw(b"x" * 100)
    response = SimpleNamespace(raw=raw, headers={"Content-Length": "100"})
    with pytest.raises(probe.ReadStop, match="announced_body") as error:
        probe.read_limited(response, 20, time.monotonic() + 5)
    assert raw.tell() == error.value.bytes_read == 0


def test_unknown_length_stream_cannot_overshoot_remaining_total():
    raw = Raw(b"x" * 100)
    response = SimpleNamespace(raw=raw, headers={})
    with pytest.raises(probe.ReadStop) as error:
        probe.read_limited(response, 19, time.monotonic() + 5)
    assert raw.tell() == error.value.bytes_read == 19


def test_short_body_completes_and_expired_deadline_reads_nothing():
    response = SimpleNamespace(raw=Raw(b"abc"), headers={})
    assert probe.read_limited(response, 20, time.monotonic() + 5) == b"abc"
    with pytest.raises(probe.ReadStop, match="deadline"):
        probe.read_limited(response, 20, time.monotonic() - 1)
