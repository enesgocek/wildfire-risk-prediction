"""Inspect framing/metadata only; never print a raw trailer or contributor contents."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pyarrow as pa
import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "outputs/reports/dataset/road_regional_diagnostic_v2/20261208T202843Z_d5733cd4"


def main():
    state = json.loads((RUN / "state.json").read_text(encoding="utf-8"))
    assert state["status"] == "stopped_on_first_transfer_failure"
    last = state["attempts"][-1]
    assert last["query_id"] == "Izmir_20171231"
    assert last["reason_code"] == "invalid_or_missing_parquet_footer"
    path = RUN / "Izmir_20171231.partial"
    raw = path.read_bytes()
    assert len(raw) == last["quarantined_partial_bytes"]
    candidates = []
    position = max(4, len(raw) - 1_048_576)
    while (position := raw.find(b"PAR1", position)) != -1:
        end = position + 4
        if end >= 12:
            footer_length = int.from_bytes(raw[end - 8 : end - 4], "little")
            if 0 < footer_length < end - 12:
                try:
                    with pq.ParquetFile(pa.BufferReader(raw[:end])) as parquet:
                        candidates.append(
                            {
                                "prefix_bytes": end,
                                "trailing_bytes": len(raw) - end,
                                "rows": parquet.metadata.num_rows,
                                "row_groups": parquet.metadata.num_row_groups,
                            }
                        )
                except Exception:
                    pass
        position += 4
    tail = raw[-8192:].lower()
    # Only fixed booleans are retained; no arbitrary decoded body text.
    signals = {
        "error_token_in_tail": b'"error"' in tail,
        "timeout_token_in_tail": b"timeout" in tail,
        "html_token_in_tail": b"<html" in tail,
        "http_chunk_ending": raw.endswith(b"\r\n0\r\n\r\n"),
    }
    output = (
        ROOT
        / "outputs/reports/dataset/road_quarantine_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "producer_sha256": digest(Path(__file__)),
        "state_sha256": digest(RUN / "state.json"),
        "source_sha256": digest(path),
        "bytes": len(raw),
        "header_matches": raw.startswith(b"PAR1"),
        "footer_matches": raw.endswith(b"PAR1"),
        "readable_prefix_candidates": candidates,
        "fixed_tail_signals": signals,
        "raw_body_or_personal_data_printed": False,
        "source_repaired_or_admitted": False,
        "network_request_performed": False,
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output.relative_to(ROOT)), **result}, indent=2))


if __name__ == "__main__":
    main()
