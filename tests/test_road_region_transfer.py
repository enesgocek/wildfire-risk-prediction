"""Offline resource, privacy, interruption and cache controls for regional transfers."""

import importlib.util
import io
from pathlib import Path
from queue import Empty
from unittest.mock import Mock

import pytest

import wildfire_risk_prediction.road_region_transfer as transfer
from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "road_regional_runner", ROOT / "scripts/quality/run_road_regional_transfer.py"
)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


@pytest.fixture
def plan():
    boxes = {p: [27, 36, 28, 37] for p in transfer.REGIONS}
    return {
        "body_budget_bytes": 512 * 1024**2,
        "wall_budget_seconds": 900,
        "worker_wall_seconds": 300,
        "min_request_interval_seconds": 5,
        "max_attempts": 8,
        "province_boxes": boxes,
        "queries": [
            {
                "id": p + "_" + t[:10].replace("-", ""),
                "province": p,
                "endpoint": transfer.ENDPOINT,
                "max_body_bytes": 64 * 1024**2,
                "body": {
                    "aoi": boxes[p],
                    "time": t,
                    "clip": True,
                    "filter": "highway=* and geometry:line",
                },
            }
            for t in sorted(transfer.TIMES)
            for p in sorted(transfer.REGIONS)
        ],
    }


@pytest.mark.parametrize("mutation", ["endpoint", "time", "clip", "budget", "count", "area"])
def test_scope_changes_are_rejected(plan, mutation):
    transfer.validate_bulk_plan(plan)
    if mutation == "endpoint":
        plan["queries"][0]["endpoint"] = "https://example.com/private"
    elif mutation == "time":
        plan["queries"][0]["body"]["time"] = "2025-01-01T00:00:00Z"
    elif mutation == "clip":
        plan["queries"][0]["body"]["clip"] = False
    elif mutation == "budget":
        plan["body_budget_bytes"] += 1
    elif mutation == "count":
        plan["max_attempts"] += 1
    else:
        plan["province_boxes"]["Antalya"][0] = -120
    with pytest.raises(ValueError):
        transfer.validate_bulk_plan(plan)


class Response(io.BytesIO):
    status = 200
    headers = {}


@pytest.mark.parametrize("kind", ["valid", "html", "large", "echo", "truncated"])
def test_stream_is_bounded_and_does_not_retain_invalid_content(tmp_path, monkeypatch, plan, kind):
    key = "synthetic-private-key-for-tests"
    data = b"PAR1" + b"x" * 24 + b"PAR1"
    if kind == "html":
        data = b"<html>login required</html>"
    elif kind == "large":
        data = b"PAR1" + b"x" * 200
    elif kind == "echo":
        data = b"PAR1" + key.encode() + b"PAR1"
    elif kind == "truncated":
        data = data[:-4]
    opener = Mock()
    opener.open.return_value = Response(data)
    monkeypatch.setattr(transfer, "build_opener", lambda *_: opener)
    queue = Mock()
    destination = tmp_path / "test.parquet"
    transfer._stream_worker(plan["queries"][0], key, destination, 64, queue)
    result = queue.put.call_args.args[0]
    assert key not in str(result)
    assert result["body_budget_consumed_upper_bound"] <= 65
    assert destination.exists() == (kind == "valid")
    if kind != "valid":
        assert not destination.with_suffix(".partial").exists()


def test_declared_oversized_response_is_not_read(tmp_path, monkeypatch, plan):
    response = Response(b"PAR1" + b"x" * 24 + b"PAR1")
    response.headers = {"Content-Length": "9999999"}
    opener = Mock()
    opener.open.return_value = response
    monkeypatch.setattr(transfer, "build_opener", lambda *_: opener)
    queue = Mock()
    transfer._stream_worker(plan["queries"][0], "private-test-key", tmp_path / "x", 64, queue)
    assert queue.put.call_args.args[0]["status"] == "declared_file_exceeds_budget"
    assert queue.put.call_args.args[0]["body_budget_consumed_upper_bound"] == 0


def test_only_owned_worker_is_terminated_and_budget_reserved(tmp_path, plan):
    context = Mock()
    child = context.Process.return_value
    child.is_alive.side_effect = [True, False, False]
    result = transfer.bounded_download(plan["queries"][0], "key", tmp_path / "x", 64, 1, context)
    child.terminate.assert_called_once()
    child.join.assert_any_call(1)
    assert result["status"] == "stopped_worker_time_budget"
    assert result["body_budget_consumed_upper_bound"] == 65


def test_crashed_child_is_safe_failure(tmp_path, plan):
    context = Mock()
    context.Process.return_value.is_alive.return_value = False
    context.Queue.return_value.get.side_effect = Empty
    result = transfer.bounded_download(plan["queries"][0], "key", tmp_path / "x", 64, 1, context)
    assert result["status"] == "stopped_worker_without_report"
    assert result["body_budget_consumed_upper_bound"] == 65


def initial_state():
    return {"plan_sha256": "test-hash", "attempts": [], "status": "new"}


def test_cached_success_skipped_and_tampering_rejected(tmp_path, plan):
    state = initial_state()
    called = []

    def download(query, key, path, cap, timeout):
        called.append(query["id"])
        path.write_bytes(b"PAR1examplePAR1")
        return {
            "status": runner.SUCCESS,
            "sha256": digest(path),
            "body_budget_consumed_upper_bound": path.stat().st_size,
        }

    result = runner.collect(
        plan,
        tmp_path,
        state,
        "private-test-key",
        download,
        monotonic=lambda: 0,
        sleep=lambda _: None,
    )
    assert len(called) == 8 and result["completed_count"] == 8
    assert "private-test-key" not in (tmp_path / "state.json").read_text(encoding="utf-8")
    runner.collect(plan, tmp_path, state, "private-test-key", Mock(side_effect=AssertionError))
    first = tmp_path / state["attempts"][0]["artifact"]
    first.write_bytes(b"tampered")
    with pytest.raises(ValueError, match="changed"):
        runner.validate_cached(state, plan, tmp_path, "test-hash")


def test_stops_at_first_failure_without_retry(tmp_path, plan):
    downloader = Mock(return_value={"status": "HTTP_403", "body_budget_consumed_upper_bound": 4097})
    state = runner.collect(plan, tmp_path, initial_state(), "key", downloader)
    assert downloader.call_count == 1 and len(state["attempts"]) == 1
    assert state["status"] == "stopped_on_first_transfer_failure"


def test_interrupted_artifact_is_not_overwritten(tmp_path, plan):
    artifact = tmp_path / (plan["queries"][0]["id"] + ".parquet")
    artifact.write_bytes(b"unrecorded")
    downloader = Mock(side_effect=AssertionError)
    state = runner.collect(plan, tmp_path, initial_state(), "key", downloader)
    assert state["status"] == "stopped_unrecorded_artifact_requires_review"
    assert artifact.read_bytes() == b"unrecorded"
    downloader.assert_not_called()


def test_wall_budget_stops_before_any_request(tmp_path, plan):
    clock = iter([0, 901, 902])
    downloader = Mock(side_effect=AssertionError)
    state = runner.collect(
        plan, tmp_path, initial_state(), "key", downloader, monotonic=lambda: next(clock)
    )
    assert state["status"] == "stopped_wall_budget"
    downloader.assert_not_called()


def test_key_not_accepted_in_command_arguments():
    text = (ROOT / "scripts/quality/run_road_regional_transfer.py").read_text(encoding="utf-8")
    assert 'add_argument("--key"' not in text
    assert "getpass.getpass" in text


def test_request_starts_are_spaced_five_seconds(tmp_path, plan):
    clock = [0.0]
    starts = []

    def download(query, key, path, cap, timeout):
        starts.append(clock[0])
        path.write_bytes(b"PAR1examplePAR1")
        clock[0] += 1
        return {
            "status": runner.SUCCESS,
            "sha256": digest(path),
            "body_budget_consumed_upper_bound": path.stat().st_size,
        }

    def sleep(seconds):
        clock[0] += seconds

    runner.collect(
        plan, tmp_path, initial_state(), "key", download, monotonic=lambda: clock[0], sleep=sleep
    )
    assert len(starts) == 8
    assert all(second - first >= 5 for first, second in zip(starts, starts[1:], strict=False))
