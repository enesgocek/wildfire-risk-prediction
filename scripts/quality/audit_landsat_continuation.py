"""Independent retained-file/counter audit of the refused non-TIFF continuation."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
OLD = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00"
RUN = BASE / "landsat_spatial_continuation_v1/20261207T234343Z_fa71c39d"


def check(condition, code):
    if not condition:
        raise ValueError(code)


def main():
    check(
        digest(RUN / "readback.json")
        == "125fc488e5210dcd1805abbae814533cb7f4bf2d74e89087b67bc67ee2827b2f",
        "Run identity",
    )
    run = json.loads((RUN / "readback.json").read_bytes())
    old = json.loads((OLD / "readback.json").read_bytes())
    check(digest(OLD / "readback.json") == run["previous_readback_sha256"], "Previous identity")
    for folder, record in ((OLD, old), (RUN, run)):
        for name, sha in record["artifact_sha256"].items():
            check(digest(folder / name) == sha, "Artifact changed")
        parent = json.loads((folder / "launcher_receipt.json").read_bytes())
        check(digest(folder / "child.log") == parent["closed_child_log_sha256"], "Closed log")
    plan = json.loads((RUN / "plan.json").read_bytes())
    for name, sha in plan["code_sha256"].items():
        check(digest(ROOT / name) == sha, "Frozen code changed")
    check(run["stop_code"] == "raster_tiff_signature_missing", "Expected scientific stop")
    rejected = json.loads((RUN / "transfer_rejection.json").read_bytes())
    invalid = OLD / "range_d86d7c60915b0f51ecc2_0_12350.bin"
    check(rejected["body_sha256"] == digest(invalid), "Exact previous HTML reply")
    check(invalid.read_bytes().lstrip().lower().startswith(b"<!do"), "HTML retained previously")
    check(not list(RUN.glob("range_d86d7c60915b0f51ecc2_*.bin")), "Rejected body not cached")
    check(rejected["raw_body_or_credentials_retained"] is False, "Rejection privacy")
    network = json.loads((RUN / "network_checkpoint.json").read_bytes())
    ledger = network["ledger"]
    check(
        [r["request"] for r in ledger]
        == list(range(old["HTTP_attempts"] + 1, run["cumulative_HTTP_attempts"] + 1)),
        "No missing continuation request rows",
    )
    check(sum(r["bytes"] for r in ledger) == run["new_body_bytes"], "Exact incremental body sum")
    check(
        old["body_bytes"] + run["new_body_bytes"]
        == network["body_bytes"]
        == run["cumulative_body_bytes"]
        <= plan["max_body_bytes"],
        "Cumulative byte bound",
    )
    check(
        old["HTTP_attempts"] + len(ledger)
        == network["request_attempts"]
        == run["cumulative_HTTP_attempts"]
        <= plan["max_requests"],
        "Cumulative request bound",
    )
    check(run["session_elapsed_seconds"] <= plan["max_seconds"] == 774, "New window bound")
    check(
        run["new_scene_arrays"] == [] and len(run["reused_scene_arrays"]) == 19,
        "Retained-only scientific arrays",
    )
    for name in run["reused_scene_arrays"]:
        check(digest(OLD / name) == digest(RUN / name), "Copied scientific bytes identical")
    check(
        json.loads((OLD / "summaries.json").read_bytes())
        == json.loads((RUN / "summaries.json").read_bytes()),
        "Four original summaries equal",
    )
    check(
        run["summary_count"] == 4
        and not run["feature_admission_or_model_prediction_or_final_merge"],
        "Incomplete run is not admitted",
    )
    out = (
        BASE
        / "landsat_continuation_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    report = {
        "status": "same_non_TIFF_reply_rejected_19_arrays_and_4_summaries_preserved",
        "analysis_date": "2026-12-08",
        "source_readback_sha256": digest(RUN / "readback.json"),
        "rejected_reply_same_as_previous": True,
        "new_request_ledger_complete": True,
        "new_body_bytes": run["new_body_bytes"],
        "new_HTTP_attempts": len(ledger),
        "cumulative_body_bytes": network["body_bytes"],
        "cumulative_HTTP_attempts": network["request_attempts"],
        "new_scientific_scene_arrays": 0,
        "all_four_provinces_complete": False,
        "remote_provider_root_cause_confirmed": False,
        "auditor_sha256": digest(Path(__file__)),
    }
    (out / "readback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(report))


if __name__ == "__main__":
    main()
