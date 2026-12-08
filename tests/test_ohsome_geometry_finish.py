import copy
import io
import json
import sys

import pytest

from scripts.quality import finish_ohsome_geometry as finish
from wildfire_risk_prediction.core_transfer import digest


@pytest.fixture
def source(tmp_path):
    base = tmp_path / "original"
    base.mkdir()
    records, queries = [], []
    body = {
        "aoi": [28.5, 36.9, 28.51, 36.91],
        "time": "2017-12-31T00:00:00Z",
        "clip": True,
        "filter": "highway=* and geometry:line",
    }
    for i in range(12):
        name = "unit_sample_stats" if i == 11 else "stat_" + str(i)
        path = base / (name + ".json")
        path.write_bytes(b"{}")
        records.append({"id": name, "artifact": path.name, "sha256": digest(path), "bytes": 2})
        queries.append({"id": name, "kind": "json", "body": copy.deepcopy(body)})
    queries.append(
        {
            "id": "unit_sample_geometry",
            "kind": "parquet",
            "response_bytes_max": 1_500_000,
            "endpoint": "https://api.heigit.org/ohsome-api/v2/extraction/features.parquet",
            "body": copy.deepcopy(body),
        }
    )
    plan = {"queries": queries}
    state = {
        "plan_sha256": finish.PLAN_SHA,
        "status": "stopped_network_or_response_check",
        "completed": records,
    }
    return plan, state, base


def test_only_one_missing_geometry_and_no_repeated_statistics(source):
    plan, state, base = source
    query, cached_bytes = finish.validate_remaining(plan, state, base)
    assert query["id"] == "unit_sample_geometry" and cached_bytes == 24


def test_changed_successful_stat_blocks_transfer(source):
    plan, state, base = source
    (base / "stat_0.json").write_bytes(b"changed")
    with pytest.raises(ValueError, match="cached response changed"):
        finish.validate_remaining(plan, state, base)


def test_more_than_one_missing_is_not_a_geometry_only_transfer(source):
    plan, state, base = source
    state["completed"].pop()
    with pytest.raises(ValueError, match="Only one"):
        finish.validate_remaining(plan, state, base)


def test_different_geometry_extent_or_budget_is_rejected(source):
    plan, state, base = source
    plan["queries"][-1]["body"]["aoi"] = [28.5, 36.9, 28.55, 36.95]
    with pytest.raises(ValueError, match="do not match"):
        finish.validate_remaining(plan, state, base)
    plan["queries"][-1]["body"] = copy.deepcopy(plan["queries"][-2]["body"])
    plan["queries"][-1]["response_bytes_max"] = 2_000_000
    with pytest.raises(ValueError, match="byte budget"):
        finish.validate_remaining(plan, state, base)


def test_one_download_preserves_checkpoint_and_second_run_uses_cache(source, tmp_path, monkeypatch):
    plan, state, base = source
    helper = tmp_path / "src/wildfire_risk_prediction/ohsome_controls.py"
    helper.parent.mkdir(parents=True)
    helper.write_bytes(b"# fixture for hash verification\n")
    (helper.parent / "ohsome_error_diagnostics.py").write_bytes(b"# error metadata fixture\n")
    plan["helper_sha256"] = digest(helper)
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    state["plan_sha256"] = digest(plan_path)
    state_path = base / "state.json"
    state_path.write_text(json.dumps(state), encoding="utf-8")
    state_bytes = state_path.read_bytes()
    monkeypatch.setattr(finish, "ROOT", tmp_path)
    monkeypatch.setattr(finish, "RUN", base)
    monkeypatch.setattr(finish, "PLAN", plan_path)
    monkeypatch.setattr(finish, "PLAN_SHA", digest(plan_path))
    monkeypatch.setattr(sys, "argv", ["finish", "--prompt-key"])
    key = "unit-test-dummy-credential"
    monkeypatch.setattr(finish, "prompt_key", lambda: key)
    calls = []

    class Response(io.BytesIO):
        status = 200

    class Opener:
        def open(self, request, timeout):
            calls.append(1)
            assert timeout == 270 and request.get_header("Authorization") == key
            return Response(b"PAR1example-parquet-shapePAR1")

    monkeypatch.setattr(finish, "build_opener", lambda *_: Opener())
    finish.main()
    saved = next(tmp_path.glob("outputs/reports/dataset/ohsome_geometry_finish_v1/*/readback.json"))
    result = json.loads(saved.read_text(encoding="utf-8"))
    assert calls == [1] and result["status"] == "one_geometry_received_not_feature_acceptance"
    assert result["original_checkpoint_unchanged"] and state_path.read_bytes() == state_bytes
    assert key not in saved.read_text(encoding="utf-8")
    monkeypatch.setattr(finish, "prompt_key", lambda: pytest.fail("no second key prompt"))
    finish.main()
    assert calls == [1]
