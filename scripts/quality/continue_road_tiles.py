"""Reuse the successful source and request smaller, exact partitions of seven boxes."""

import argparse
import getpass
import hashlib
import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from shapely.geometry import box
from shapely.ops import unary_union

import wildfire_risk_prediction.road_region_transfer as transfer
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.road_region_diagnostics import classified_stream_worker

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "regional_diagnostic_parent", ROOT / "scripts/quality/continue_road_regional_diagnostic.py"
)
previous = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(previous)
parent = previous.parent
SOURCE_RUN = "outputs/reports/dataset/road_regional_diagnostic_v2/20261208T202843Z_d5733cd4"
SOURCE_SHA = "8e543d44be3d88e7c7e1fa505568e2991e6bf0816394bfa29b35aec59d5453e1"


def split_box(bounds):
    west, south, east, north = bounds
    middle_x, middle_y = (west + east) / 2, (south + north) / 2
    return [
        [west, south, middle_x, middle_y],
        [middle_x, south, east, middle_y],
        [west, middle_y, middle_x, north],
        [middle_x, middle_y, east, north],
    ]


def prepare_contract():
    old_contract, original_runtime, _ = previous.prepare_contract()
    source = ROOT / SOURCE_RUN
    if digest(source / "state.json") != SOURCE_SHA:
        raise ValueError("Reviewed source run changed")
    state = json.loads((source / "state.json").read_text(encoding="utf-8"))
    completed = parent.validate_cached(state, original_runtime, source, state["plan_sha256"])
    if completed != {"Antalya_20171231"} or len(state["attempts"]) != 2:
        raise ValueError("Only the reviewed one-success/one-failure run may be continued")
    if state["attempts"][1].get("reason_code") != "invalid_or_missing_parquet_footer":
        raise ValueError("Unexpected failure scope")
    prior_bytes = old_contract["previous_consumed_bytes"] + sum(
        r["body_budget_consumed_upper_bound"] for r in state["attempts"]
    )
    queries = []
    partitions = []
    for query in original_runtime["queries"]:
        if query["id"] in completed:
            continue
        boxes = split_box(query["body"]["aoi"])
        if not unary_union([box(*bounds) for bounds in boxes]).equals(box(*query["body"]["aoi"])):
            raise ValueError("Partitions do not exactly cover the original query box")
        partitions.append(
            {"original_id": query["id"], "tile_count": 4, "union_equals_original_box": True}
        )
        for index, bounds in enumerate(boxes):
            queries.append(
                {
                    **query,
                    "id": query["id"] + f"_T{index}",
                    "original_query_id": query["id"],
                    "max_body_bytes": 16 * 1024**2,
                    "body": {**query["body"], "aoi": bounds},
                }
            )
    if len(queries) != 28 or prior_bytes != 36_826_766:
        raise ValueError("Unexpected continuation count or prior budget")
    full_budget = 512 * 1024**2
    if prior_bytes + 28 * (16 * 1024**2 + 1) > full_budget:
        raise ValueError("Worst-case body budget would exceed combined cap")
    successful = state["attempts"][0]
    contract = {
        "version": "road_tiled_continuation_v1",
        "source_plan_sha256": previous.PLAN_SHA,
        "source_run": SOURCE_RUN,
        "source_state_sha256": SOURCE_SHA,
        "previous_contract": old_contract,
        "previous_attempts": 3,
        "previous_consumed_bytes": prior_bytes,
        "max_new_attempts": 28,
        "max_combined_attempts": 31,
        "max_combined_body_bytes": full_budget,
        "new_body_budget_bytes": full_budget - prior_bytes,
        "new_window_seconds": 1800,
        "worker_wall_seconds": 300,
        "closure_grace_seconds_max": 20,
        "min_request_interval_seconds": 5,
        "queries": queries,
        "partition_proof": partitions,
        "reused_sources": [
            {
                "query_id": successful["query_id"],
                "path": SOURCE_RUN + "/" + successful["artifact"],
                "sha256": successful["sha256"],
                "bytes": successful["body_budget_consumed_upper_bound"],
            }
        ],
        "code_pins": {
            str(Path(__file__).relative_to(ROOT)): digest(Path(__file__)),
            "src/wildfire_risk_prediction/road_region_diagnostics.py": digest(
                ROOT / "src/wildfire_risk_prediction/road_region_diagnostics.py"
            ),
        },
        "spatial_or_feature_acceptance": False,
        "labels_training_or_final_merge": False,
    }
    runtime = {
        **original_runtime,
        "queries": queries,
        "max_attempts": 28,
        "body_budget_bytes": contract["new_body_budget_bytes"],
        "wall_budget_seconds": 1800,
    }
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
        print(
            json.dumps(
                {
                    "status": "offline_checked_no_network",
                    "contract_sha256": contract_sha,
                    "new_queries": len(runtime["queries"]),
                    "reused_sources": len(contract["reused_sources"]),
                    "previous_consumed_bytes": contract["previous_consumed_bytes"],
                    "remaining_body_budget_bytes": runtime["body_budget_bytes"],
                    "window_seconds": runtime["wall_budget_seconds"],
                    "partition_proof": contract["partition_proof"],
                }
            )
        )
        return
    if args.resume:
        output = parent.inside_root(args.resume)
        if not output.is_relative_to(ROOT / "outputs/reports/dataset/road_tiled_download_v1"):
            raise ValueError("Unexpected resume directory")
        state = json.loads((output / "state.json").read_text(encoding="utf-8"))
        parent.validate_cached(state, runtime, output, contract_sha)
        if any(r["status"] == "started_requires_review_if_interrupted" for r in state["attempts"]):
            raise ValueError("Interrupted attempt requires review")
    else:
        output = (
            ROOT
            / "outputs/reports/dataset/road_tiled_download_v1"
            / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
        )
        output.mkdir(parents=True, exist_ok=False)
        (output / "contract.json").write_text(
            json.dumps(contract, indent=2) + "\n", encoding="utf-8"
        )
        state = {
            "version": "road_tiled_download_v1",
            "plan_sha256": contract_sha,
            "attempts": [],
            "status": "awaiting_private_key",
            "completed_count": 0,
            "key_persisted": False,
            "labels_training_or_final_merge": False,
        }
        parent.save_state(output, state)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("28 kucuk dosya; Antalya yeniden istenmez. Onceki dahil 512 MiB; yeni pencere 30 dk.")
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
    if result["status"] == "eight_sources_received_not_spatial_acceptance":
        result["status"] = "remaining_28_tiles_received_not_spatial_acceptance"
        parent.save_state(output, result)
    print(result["status"], "; tamamlanan kucuk dosya:", result["completed_count"], "/ 28")
    if result["attempts"]:
        print("Guvenli neden kodu:", result["attempts"][-1].get("reason_code"))


if __name__ == "__main__":
    main()
