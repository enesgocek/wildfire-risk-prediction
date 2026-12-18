"""Safe failure reasons, incomplete-source quarantine and budget carry-forward."""

import importlib.util
import io
from multiprocessing.reduction import ForkingPickler
from pathlib import Path
from unittest.mock import Mock

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import wildfire_risk_prediction.road_region_diagnostics as diagnostic
from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "regional_diagnostic_driver", ROOT / "scripts/quality/continue_road_regional_diagnostic.py"
)
driver = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(driver)


class Response(io.BytesIO):
    status = 200

    def __init__(self, data, headers=None):
        super().__init__(data)
        self.headers = headers or {}


def parquet_bytes():
    sink = io.BytesIO()
    pq.write_table(
        pa.table(
            {
                name: ["synthetic"]
                for name in [
                    "geom",
                    "osm_id",
                    "osm_type",
                    "tags",
                    "edit_timestamp",
                    "valid_to_timestamp",
                ]
            }
        ),
        sink,
    )
    return sink.getvalue()


def run_worker(tmp_path, monkeypatch, raw, headers=None, cap=100_000):
    opener = Mock()
    opener.open.return_value = Response(raw, headers)
    monkeypatch.setattr(diagnostic, "build_opener", lambda *_: opener)
    queue = Mock()
    path = tmp_path / "source.parquet"
    diagnostic.classified_stream_worker(
        {"body": {}}, "synthetic-private-key-value", path, cap, queue
    )
    return queue.put.call_args.args[0], path


def test_valid_parquet_has_metadata_not_spatial_acceptance(tmp_path, monkeypatch):
    raw = parquet_bytes()
    result, path = run_worker(tmp_path, monkeypatch, raw, {"Content-Length": str(len(raw))})
    assert result["status"] == "downloaded_not_feature_admitted"
    assert result["parquet_rows"] == 1 and result["parquet_row_groups"] == 1
    assert result["content_length_matches"] and result["parquet_footer_matches"]
    assert digest(path) == result["sha256"]


def test_full_large_stream_missing_footer_is_quarantined_with_specific_code(tmp_path, monkeypatch):
    raw = b"PAR1" + b"x" * 70_000 + b"FAIL"
    result, path = run_worker(tmp_path, monkeypatch, raw)
    assert result["reason_code"] == "invalid_or_missing_parquet_footer"
    assert result["body_budget_consumed_upper_bound"] == len(raw)
    assert result["phase"] == "validating_framing"
    assert not path.exists()
    assert path.with_suffix(".partial").read_bytes() == raw
    assert result["partial_is_not_accepted_source"]


@pytest.mark.parametrize("failure", ["content_length", "header", "metadata", "encoding", "size"])
def test_distinct_safe_failure_codes(tmp_path, monkeypatch, failure):
    raw, headers = parquet_bytes(), {}
    expected = {
        "content_length": "content_length_mismatch",
        "header": "invalid_parquet_header",
        "metadata": "parquet_metadata_unreadable",
        "encoding": "unsupported_content_encoding",
        "size": "declared_file_exceeds_budget",
    }[failure]
    if failure == "content_length":
        headers["Content-Length"] = str(len(raw) + 100)
    elif failure == "header":
        raw = b"<html>must not be printed or retained</html>"
    elif failure == "metadata":
        raw = b"PAR1" + b"x" * 100 + b"PAR1"
    elif failure == "encoding":
        headers["Content-Encoding"] = "gzip"
    else:
        headers["Content-Length"] = "999999999"
    result, path = run_worker(tmp_path, monkeypatch, raw, headers)
    assert result["reason_code"] == expected and not path.exists()
    assert "must not be printed" not in str(result)
    if failure == "header":
        assert not path.with_suffix(".partial").exists()


def test_key_spanning_stream_blocks_is_not_retained(tmp_path, monkeypatch):
    key = b"synthetic-private-key-value"
    raw = b"PAR1" + b"x" * (65536 - 4 - 10) + key + b"x" * 10 + b"PAR1"
    result, path = run_worker(tmp_path, monkeypatch, raw)
    assert result["reason_code"] == "credential_echo_rejected"
    assert key.decode() not in str(result)
    assert not path.exists() and not path.with_suffix(".partial").exists()


def test_missing_required_source_schema_is_not_admitted(tmp_path, monkeypatch):
    sink = io.BytesIO()
    pq.write_table(pa.table({"irrelevant": [1]}), sink)
    result, path = run_worker(tmp_path, monkeypatch, sink.getvalue())
    assert result["reason_code"] == "required_source_columns_missing"
    assert not path.exists()


def test_worker_is_importable_by_spawn_without_private_command_arguments():
    assert ForkingPickler.dumps(diagnostic.classified_stream_worker)


def test_previous_spent_bytes_are_carried_without_editing_failed_run():
    if not (ROOT / driver.FAILED).is_file():
        pytest.skip("Local research archive required: road_region_diagnostics")
    before = digest(ROOT / driver.FAILED)
    contract, runtime, sha = driver.prepare_contract()
    assert digest(ROOT / driver.FAILED) == before == driver.FAILED_SHA
    assert contract["max_combined_attempts"] == 9
    assert runtime["max_attempts"] == 8
    assert runtime["body_budget_bytes"] + 8_650_582 == 512 * 1024**2
    assert len(sha) == 64
