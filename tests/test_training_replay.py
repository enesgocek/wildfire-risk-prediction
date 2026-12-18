"""Keep replay bindings local and preserve the 2022 selection."""

import json

import pytest

from scripts.training.replay_monthly import bind, verify_winner
from wildfire_risk_prediction.core_transfer import digest


def test_bind_checks_scope_and_does_not_overwrite(tmp_path):
    run = tmp_path / "replay"
    run.mkdir()
    config = tmp_path / "template.json"
    config.write_text('{"old":"a","old_sha256":"b","limit":10}')
    result = run / "result.json"
    result.write_text("{}")
    with pytest.raises(ValueError):
        bind(run, config, old=config)
    with pytest.raises(ValueError):
        bind(run, config, limit=result)
    generated = bind(run, config, old=result)
    assert json.loads(generated.read_bytes()) == {
        "old": "result.json",
        "old_sha256": digest(result),
        "limit": 10,
    }
    assert json.loads(config.read_bytes())["old"] == "a"
    with pytest.raises(FileExistsError):
        bind(run, config, old=result)


def test_different_winner_stops_before_evaluation(tmp_path):
    summary = tmp_path / "summary.json"
    summary.write_text('{"selected_2022_approach":"different"}')
    with pytest.raises(ValueError, match="winner changed"):
        verify_winner(summary, {"selected_candidate": "frozen"})


def test_other_zip_rejected_before_extraction(tmp_path):
    from scripts.training.replay_monthly import unpack_approved

    archive = tmp_path / "other.zip"
    archive.write_bytes(b"unexpected")
    with pytest.raises(ValueError, match="Unrecognized"):
        unpack_approved(archive, tmp_path / "work", {"archive_sha256": "0" * 64})
    assert not (tmp_path / "work").exists()
