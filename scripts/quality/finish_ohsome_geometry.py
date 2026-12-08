"""Fetch only the missing geometry with a documented longer wait; preserve the batch."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.ohsome_controls import NoRedirect, prompt_key, validate_payload
from wildfire_risk_prediction.ohsome_error_diagnostics import safe_error_metadata

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "outputs/reports/dataset/ohsome_controls_download_v1/20261208T184350Z_d3782b99"
PLAN = ROOT / "outputs/reports/dataset/ohsome_controls_plan_v1/20261208T181243Z_9d1b634b/plan.json"
PLAN_SHA = "c3719504f51f7f16c863f2697dabd4a56a6890a72c3dd36e5fe61a82532aa7f1"


def validate_remaining(plan, state, base):
    if state["plan_sha256"] != PLAN_SHA or state["status"] != "stopped_network_or_response_check":
        raise ValueError("Unexpected source checkpoint")
    queries = {q["id"]: q for q in plan["queries"]}
    records = state["completed"]
    done = {r["id"] for r in records}
    if len(records) != 12 or len(done) != 12 or set(queries) - done != {"unit_sample_geometry"}:
        raise ValueError("Only one missing geometry may be fetched")
    total = 0
    for record in records:
        query = queries[record["id"]]
        name = record["id"] + ".json"
        if record["artifact"] != name or query["kind"] != "json":
            raise ValueError("Unexpected cached artifact")
        path = base / name
        if digest(path) != record["sha256"] or path.stat().st_size != record["bytes"]:
            raise ValueError("Successful cached response changed")
        total += record["bytes"]
    query = queries["unit_sample_geometry"]
    if query["endpoint"] != "https://api.heigit.org/ohsome-api/v2/extraction/features.parquet":
        raise ValueError("Unexpected extraction endpoint")
    if query["body"] != {**queries["unit_sample_stats"]["body"]}:
        raise ValueError("Geometry and successful small-area stats do not match")
    if query["body"]["time"] != "2017-12-31T00:00:00Z" or query["body"]["clip"] is not True:
        raise ValueError("Unexpected time or clip")
    if query["response_bytes_max"] != 1_500_000 or total + 1_500_000 > 2_097_152:
        raise ValueError("Existing combined byte budget would be exceeded")
    return query, total


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan-only", action="store_true")
    mode.add_argument("--prompt-key", action="store_true")
    args = parser.parse_args()
    if digest(PLAN) != PLAN_SHA:
        raise ValueError("Frozen plan changed")
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    protocol_helper = ROOT / "src/wildfire_risk_prediction/ohsome_controls.py"
    if digest(protocol_helper) != plan["helper_sha256"]:
        raise ValueError("Frozen response protocol changed")
    state_path = RUN / "state.json"
    source_state_sha = digest(state_path)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    query, cached_bytes = validate_remaining(plan, state, RUN)
    existing = ROOT / "outputs/reports/dataset/ohsome_geometry_finish_v1"
    for receipt in sorted(existing.glob("*/readback.json")):
        saved = json.loads(receipt.read_text(encoding="utf-8"))
        if (
            saved.get("status") == "one_geometry_received_not_feature_acceptance"
            and saved["plan"]["source_state_sha256"] == source_state_sha
            and saved["plan"]["source_plan_sha256"] == PLAN_SHA
        ):
            artifact = receipt.parent / "unit_sample_geometry.parquet"
            if digest(artifact) != saved["artifact_sha256"]:
                raise ValueError("Previously successful geometry changed")
            print("Basarili geometri zaten mevcut; yeni istek/anahtar girisi yok.")
            print("Sonuc klasoru:", receipt.parent.relative_to(ROOT))
            return
    request_plan = {
        "source_plan_sha256": PLAN_SHA,
        "source_state_sha256": source_state_sha,
        "query": query,
        "cached_bytes": cached_bytes,
        "new_requests_max": 1,
        "socket_timeout_seconds": 270,
        "deadline_seconds": 330,
        "official_server_extraction_timeout_seconds": 240,
        "timeout_source": "https://docs.ohsome.org/ohsome-api/v2/reference/api.html",
        "new_response_bytes_max": 1_500_000,
        "combined_bytes_max": 2_097_152,
        "producer_sha256": digest(Path(__file__)),
        "protocol_helper_sha256": digest(ROOT / "src/wildfire_risk_prediction/ohsome_controls.py"),
        "safe_error_helper_sha256": digest(
            ROOT / "src/wildfire_risk_prediction/ohsome_error_diagnostics.py"
        ),
        "automatic_retry_redirect_or_repeated_successful_request": False,
    }
    if args.plan_only:
        print(json.dumps({"status": "offline_only_no_key_no_network", **request_plan}))
        return
    key = prompt_key()
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_geometry_finish_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    result = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "plan": request_plan,
        "status": "request_started",
        "phase": "opening_response",
        "attempts": 1,
        "bytes_received": 0,
        "unit_or_feature_admitted": False,
    }
    request = Request(
        query["endpoint"],
        data=json.dumps(query["body"]).encode(),
        method="POST",
        headers={"Authorization": key, "Content-Type": "application/json"},
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=270) as response:
            if response.status != 200:
                raise ValueError("HTTP status")
            result["phase"] = "reading_response"
            blocks = []
            while True:
                if time.monotonic() - started >= 330:
                    raise TimeoutError("Elapsed budget")
                block = response.read(min(65536, 1_500_000 - result["bytes_received"] + 1))
                if not block:
                    break
                blocks.append(block)
                result["bytes_received"] += len(block)
                if result["bytes_received"] > 1_500_000:
                    raise ValueError("Byte budget")
            raw = b"".join(blocks)
            result["phase"] = "validating_parquet"
            validate_payload(raw, query, key)
        target = output / "unit_sample_geometry.parquet"
        target.write_bytes(raw)
        result.update(
            status="one_geometry_received_not_feature_acceptance",
            phase="complete",
            artifact_sha256=digest(target),
        )
    except HTTPError as error:
        result["status"] = "stopped_HTTP_" + str(error.code)
        result["safe_http_error"] = safe_error_metadata(error)
    except (URLError, TimeoutError, OSError, ValueError) as error:
        result["status"] = "stopped_without_retry"
        result["exception_type"] = type(error).__name__
    result["elapsed_seconds"] = time.monotonic() - started
    result["original_checkpoint_unchanged"] = digest(state_path) == source_state_sha
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result["status"])
    print("Sonuc klasoru:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
