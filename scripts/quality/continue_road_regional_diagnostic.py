"""Diagnosed, bounded continuation; keep the failed run and its budget cost unchanged."""

import argparse
import getpass
import hashlib
import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import wildfire_risk_prediction.road_region_transfer as transfer
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.road_region_diagnostics import classified_stream_worker

ROOT = Path(__file__).resolve().parents[2]
PLAN = "outputs/reports/dataset/road_regional_plan_v1/20261208T201502Z_3a152e52/plan.json"
PLAN_SHA = "f48b3236245381dcc5f09c202be4ea28b63f0dad83367bde2acb66e90f2be149"
FAILED = "outputs/reports/dataset/road_regional_download_v1/20261208T202111Z_84fdfc1b/state.json"
FAILED_SHA = "3e40fd0fe52dee48a6a04d2f3c1496942c927ba763386059f6e3b58900d01818"
PARENT = ROOT / "scripts/quality/run_road_regional_transfer.py"
SPEC = importlib.util.spec_from_file_location("regional_parent", PARENT)
parent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(parent)


def prepare_contract():
    if digest(ROOT / PLAN) != PLAN_SHA or digest(ROOT / FAILED) != FAILED_SHA:
        raise ValueError("Original plan or failed checkpoint changed")
    _, plan = parent.load_plan(PLAN)
    failure = json.loads((ROOT / FAILED).read_text(encoding="utf-8"))
    attempts = failure["attempts"]
    if failure["completed_count"] != 0 or len(attempts) != 1:
        raise ValueError("Only the reviewed failed run may be continued")
    record = attempts[0]
    if (
        record["query_id"] != "Antalya_20171231"
        or record["status"] != "network_or_response_failure"
        or record["exception_type"] != "ValueError"
        or record["partial_file_bytes"] != 0
    ):
        raise ValueError("Unexpected previous failure")
    consumed = record["body_budget_consumed_upper_bound"]
    if consumed != 8_650_582:
        raise ValueError("Previous response budget changed")
    contract = {
        "version": "road_regional_diagnostic_v2",
        "source_plan_sha256": PLAN_SHA,
        "failed_checkpoint": FAILED,
        "failed_checkpoint_sha256": FAILED_SHA,
        "previous_attempts": 1,
        "previous_consumed_bytes": consumed,
        "max_new_attempts": 8,
        "max_combined_attempts": 9,
        "max_combined_body_bytes": plan["body_budget_bytes"],
        "new_body_budget_bytes": plan["body_budget_bytes"] - consumed,
        "new_window_seconds": 900,
        "worker_wall_seconds": 300,
        "closure_grace_seconds_max": 20,
        "code_pins": {
            str(Path(__file__).relative_to(ROOT)): digest(Path(__file__)),
            "src/wildfire_risk_prediction/road_region_diagnostics.py": digest(
                ROOT / "src/wildfire_risk_prediction/road_region_diagnostics.py"
            ),
        },
        "source_acceptance": "framing_and_metadata_only_not_spatial_or_temporal_acceptance",
        "quarantine": "incomplete_non_echoed_body_may_be_retained_locally_never_model_or_Git",
        "labels_training_or_final_merge": False,
    }
    # The old plan is immutable. Only this new contract reduces the remaining
    # budget; the original failed run is neither edited nor replayed implicitly.
    runtime = {**plan, "body_budget_bytes": contract["new_body_budget_bytes"]}
    sha = hashlib.sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()
    return contract, runtime, sha


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan-only", action="store_true")
    mode.add_argument("--prompt-key", action="store_true")
    parser.add_argument("--resume")
    args = parser.parse_args()
    contract, runtime, contract_sha = prepare_contract()
    if args.plan_only:
        print(json.dumps({"status": "offline_checked_no_network", **contract}))
        return
    if args.resume:
        output = parent.inside_root(args.resume)
        if not output.is_relative_to(ROOT / "outputs/reports/dataset/road_regional_diagnostic_v2"):
            raise ValueError("Unexpected resume directory")
        state = json.loads((output / "state.json").read_text(encoding="utf-8"))
        parent.validate_cached(state, runtime, output, contract_sha)
        if any(r["status"] == "started_requires_review_if_interrupted" for r in state["attempts"]):
            raise ValueError("Interrupted attempt requires local review")
    else:
        output = (
            ROOT
            / "outputs/reports/dataset/road_regional_diagnostic_v2"
            / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
        )
        output.mkdir(parents=True, exist_ok=False)
        (output / "contract.json").write_text(
            json.dumps(contract, indent=2) + "\n", encoding="utf-8"
        )
        state = {
            "version": "road_regional_diagnostic_v2",
            "plan_sha256": contract_sha,
            "attempts": [],
            "status": "awaiting_private_key",
            "completed_count": 0,
            "key_persisted": False,
            "labels_training_or_final_merge": False,
        }
        parent.save_state(output, state)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print(
        "En fazla 8 YENI istek (onceki dahil 9); onceki baytlar dahil 512 MiB; yeni pencere 15 dk."
    )
    key = getpass.getpass("ohsome kisisel erisim anahtari (gizli): ").strip()
    if len(key) < 16 or any(c.isspace() for c in key):
        raise ValueError("Key shape invalid; value not displayed")
    original_worker = transfer._stream_worker
    transfer._stream_worker = classified_stream_worker
    try:
        result = parent.collect(runtime, output, state, key, downloader=transfer.bounded_download)
    finally:
        transfer._stream_worker = original_worker
        key = None
    print(result["status"], "; tamamlanan:", result["completed_count"], "/ 8")
    if result["attempts"]:
        last = result["attempts"][-1]
        print("Guvenli neden kodu:", last.get("reason_code"))
    print("Etiket, egitim veya nihai veriseti kabulu degildir.")


if __name__ == "__main__":
    main()
