import io
import json
import sys
from pathlib import Path
from urllib.error import HTTPError

import pytest

from scripts.quality import run_ohsome_road_controls as runner
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.ohsome_controls import API

KEY = "unit-test-dummy-credential"


@pytest.fixture
def setup_runner(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    helper = tmp_path / "src/wildfire_risk_prediction/ohsome_controls.py"
    helper.parent.mkdir(parents=True)
    helper.write_bytes(b"# offline test fixture; not a production helper\n")
    query = {
        "id": "one",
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
    plan = {
        "queries": [query],
        "new_requests_max": 1,
        "total_bytes_max": 2097152,
        "deadline_seconds": 600,
        "socket_timeout_seconds": 30,
        "runner_sha256": digest(Path(runner.__file__)),
        "helper_sha256": digest(helper),
        "inputs_sha256": {},
    }
    path = tmp_path / "outputs/reports/dataset/ohsome_controls_plan_v1/test/plan.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(plan), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["runner", "--plan", str(path), "--prompt-key"])
    monkeypatch.setattr(runner, "prompt_key", lambda: KEY)
    monkeypatch.setattr(runner.time, "sleep", lambda _: None)
    return tmp_path, path


class Response(io.BytesIO):
    status = 200
    headers = {"x-ratelimit-remaining": "9"}


def success():
    return Response(
        json.dumps(
            {
                "apiVersion": "2.1.3",
                "attribution": {"text": "OpenStreetMap contributors"},
                "result": {"timestamp": ["2017-12-31T00:00:00Z"], "value": [100]},
            }
        ).encode()
    )


def test_success_checkpoint_never_persists_secret(setup_runner, monkeypatch, capsys):
    root, _ = setup_runner
    calls = []

    class Opener:
        def open(self, request, timeout):
            calls.append(request.full_url)
            assert request.get_header("Authorization") == KEY
            return success()

    monkeypatch.setattr(runner, "build_opener", lambda *_: Opener())
    runner.main()
    state_path = next(root.glob("outputs/reports/dataset/ohsome_controls_download_v1/*/state.json"))
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert len(calls) == 1 and len(state["completed"]) == 1
    assert state["status"] == "transfer_complete_not_geometric_or_feature_acceptance"
    for path in state_path.parent.iterdir():
        assert KEY.encode() not in path.read_bytes()
    assert KEY not in capsys.readouterr().out


def test_403_stops_without_retry_or_body_persistence(setup_runner, monkeypatch, capsys):
    root, _ = setup_runner
    calls = []

    class Opener:
        def open(self, request, timeout):
            calls.append(1)
            raise HTTPError(request.full_url, 403, "Quota", {}, io.BytesIO(KEY.encode()))

    monkeypatch.setattr(runner, "build_opener", lambda *_: Opener())
    runner.main()
    state_path = next(root.glob("outputs/reports/dataset/ohsome_controls_download_v1/*/state.json"))
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert calls == [1] and state["status"] == "stopped_HTTP_403"
    assert state["completed"] == []
    assert KEY.encode() not in state_path.read_bytes()
    assert KEY not in capsys.readouterr().out


def test_tampered_cache_fails_before_key_prompt(setup_runner, monkeypatch):
    root, plan = setup_runner

    class Opener:
        def open(self, request, timeout):
            return success()

    monkeypatch.setattr(runner, "build_opener", lambda *_: Opener())
    runner.main()
    state_path = next(root.glob("outputs/reports/dataset/ohsome_controls_download_v1/*/state.json"))
    (state_path.parent / "one.json").write_bytes(b"changed")
    monkeypatch.setattr(
        sys,
        "argv",
        ["runner", "--plan", str(plan), "--prompt-key", "--resume", str(state_path.parent)],
    )
    monkeypatch.setattr(runner, "prompt_key", lambda: pytest.fail("must not request key"))
    with pytest.raises(ValueError, match="Cached artifact changed"):
        runner.main()
