"""Bounded private-key transfer; no model fitting or final feature merge."""

import argparse
import getpass
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.road_region_transfer import bounded_download, validate_bulk_plan

ROOT = Path(__file__).resolve().parents[2]
SUCCESS = "downloaded_not_feature_admitted"


def inside_root(name):
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("Path outside project")
    return path


def load_plan(name):
    path = inside_root(name)
    plan = json.loads(path.read_text(encoding="utf-8"))
    validate_bulk_plan(plan)
    for filename, sha in {**plan["source_pins"], **plan["code_pins"]}.items():
        if digest(inside_root(filename)) != sha:
            raise ValueError("Pinned plan source or code changed")
    return path, plan


def validate_cached(state, plan, output, plan_sha):
    if state["plan_sha256"] != plan_sha:
        raise ValueError("Checkpoint belongs to a different plan")
    queries = {q["id"]: q for q in plan["queries"]}
    completed = set()
    if len(state["attempts"]) > plan["max_attempts"]:
        raise ValueError("Checkpoint exceeds request budget")
    for index, record in enumerate(state["attempts"], start=1):
        if record["query_id"] not in queries or record["attempt"] != index:
            raise ValueError("Unexpected checkpoint query")
        consumed = record["body_budget_consumed_upper_bound"]
        if type(consumed) is not int or not 0 <= consumed <= 64 * 1024**2 + 1:
            raise ValueError("Unexpected response budget counter")
        if record["status"] == SUCCESS:
            identifier = record["query_id"]
            artifact = output / record["artifact"]
            if record["artifact"] != identifier + ".parquet" or identifier in completed:
                raise ValueError("Unexpected cache artifact")
            if digest(artifact) != record["sha256"] or artifact.stat().st_size != consumed:
                raise ValueError("Cached artifact changed")
            completed.add(identifier)
    return completed


def save_state(output, state):
    temporary = output / "state.pending.json"
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output / "state.json")


def collect(
    plan,
    output,
    state,
    key,
    downloader=bounded_download,
    monotonic=time.monotonic,
    sleep=time.sleep,
):
    completed = validate_cached(state, plan, output, state["plan_sha256"])
    started = monotonic()
    previous_start = None
    for query in plan["queries"]:
        if query["id"] in completed:
            continue
        spent = sum(r["body_budget_consumed_upper_bound"] for r in state["attempts"])
        remaining = plan["body_budget_bytes"] - spent
        if len(state["attempts"]) >= plan["max_attempts"] or remaining < 4097:
            state["status"] = "stopped_total_request_or_byte_budget"
            break
        if previous_start is not None:
            sleep(max(0, plan["min_request_interval_seconds"] - (monotonic() - previous_start)))
        left = plan["wall_budget_seconds"] - (monotonic() - started)
        if left < 1:
            state["status"] = "stopped_wall_budget"
            break
        artifact = output / (query["id"] + ".parquet")
        if artifact.exists() or artifact.with_suffix(".partial").exists():
            state["status"] = "stopped_unrecorded_artifact_requires_review"
            break
        cap = min(query["max_body_bytes"], remaining - 1)
        # Persist the attempt before starting the network call. A killed parent
        # conservatively reserves the full cap and never silently reissues it.
        record = {
            "attempt": len(state["attempts"]) + 1,
            "query_id": query["id"],
            "status": "started_requires_review_if_interrupted",
            "body_budget_consumed_upper_bound": cap + 1,
        }
        state["attempts"].append(record)
        state["status"] = "running"
        save_state(output, state)
        previous_start = monotonic()
        print("Aktarim:", query["id"], flush=True)
        result = downloader(query, key, artifact, cap, min(plan["worker_wall_seconds"], left))
        record.update(result)
        if result["status"] == SUCCESS:
            record["artifact"] = artifact.name
            completed.add(query["id"])
        else:
            state["status"] = "stopped_on_first_transfer_failure"
            save_state(output, state)
            break
        save_state(output, state)
    else:
        state["status"] = "eight_sources_received_not_spatial_acceptance"
    state["completed_count"] = len(completed)
    state["last_window_elapsed_seconds"] = monotonic() - started
    state["body_budget_consumed_upper_bound"] = sum(
        r["body_budget_consumed_upper_bound"] for r in state["attempts"]
    )
    save_state(output, state)
    return state


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--prompt-key", action="store_true")
    parser.add_argument("--resume", help="Existing result directory, relative to project")
    args = parser.parse_args()
    path, plan = load_plan(args.plan)
    if args.plan_only:
        print("PASS offline_plan; 8 sorgu, 512 MiB, 900 saniye; ag istegi yok.")
        return
    if not args.prompt_key:
        parser.error("Use --prompt-key; no key arguments or environment storage")
    if args.resume:
        output = inside_root(args.resume)
        if not output.is_relative_to(ROOT / "outputs/reports/dataset/road_regional_download_v1"):
            raise ValueError("Unexpected resume directory")
        state = json.loads((output / "state.json").read_text(encoding="utf-8"))
        validate_cached(state, plan, output, digest(path))
        if any(r["status"] == "started_requires_review_if_interrupted" for r in state["attempts"]):
            raise ValueError("Interrupted attempt requires local review before resume")
    else:
        output = (
            ROOT
            / "outputs/reports/dataset/road_regional_download_v1"
            / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
        )
        output.mkdir(parents=True, exist_ok=False)
        state = {
            "version": "road_regional_download_v1",
            "plan_sha256": digest(path),
            "plan": str(path.relative_to(ROOT)),
            "attempts": [],
            "status": "awaiting_private_key",
            "completed_count": 0,
            "key_persisted": False,
            "labels_training_or_final_merge": False,
        }
        save_state(output, state)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("En fazla 8 istek, 512 MiB toplam govde, bu pencerede 15 dakika. Hata halinde durur.")
    key = getpass.getpass("ohsome kisisel erisim anahtari (gizli): ").strip()
    if len(key) < 16 or any(c.isspace() for c in key):
        raise ValueError("Key shape invalid; value not displayed")
    try:
        result = collect(plan, output, state, key)
    finally:
        key = None
    print(result["status"], "; etiket veya nihai veriseti kabulu degildir.")
    print("Tamamlanan dosya:", result["completed_count"], "/ 8")


if __name__ == "__main__":
    main()
