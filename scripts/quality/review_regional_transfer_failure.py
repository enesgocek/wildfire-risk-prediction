"""Record what the first regional failure proves, without guessing the missing reason."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from continue_road_regional_diagnostic import FAILED, FAILED_SHA, prepare_contract

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]


def main():
    contract, _, contract_sha = prepare_contract()
    state = json.loads((ROOT / FAILED).read_text(encoding="utf-8"))
    record = state["attempts"][0]
    assert record["phase"] == "reading_response"
    assert record["elapsed_seconds"] < 300
    assert 0 < record["body_budget_consumed_upper_bound"] < 64 * 1024**2
    output = (
        ROOT
        / "outputs/reports/dataset/road_regional_failure_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "producer_sha256": digest(Path(__file__)),
        "source_state_sha256": FAILED_SHA,
        "completed_sources": 0,
        "attempted_sources": 1,
        "received_body_bytes": record["body_budget_consumed_upper_bound"],
        "elapsed_seconds": record["elapsed_seconds"],
        "observed_exception": record["exception_type"],
        "recorded_phase": record["phase"],
        "per_file_byte_or_parent_worker_time_limit_reached": False,
        "exact_value_error_branch_known": False,
        "failed_body_retained_by_original_worker": False,
        "API_key_quota_corruption_or_server_cause_proven": False,
        "new_diagnostic_contract_sha256": contract_sha,
        "new_diagnostic_contract": contract,
        "automatic_retry_or_network_performed_by_review": False,
        "labels_training_or_final_merge": False,
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Inceleme klasoru:", output.relative_to(ROOT))
    print("PASS failure_readback; kesin hata dali bilinmiyor; yeni ag istegi yok.")


if __name__ == "__main__":
    main()
