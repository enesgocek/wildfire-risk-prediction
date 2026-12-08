"""User-run bounded diagnostic batch, one hidden key entry and safe checkpoints."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.ohsome_controls import (
    NoRedirect,
    prompt_key,
    validate_payload,
    validate_plan,
)

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan-only", action="store_true")
    mode.add_argument("--prompt-key", action="store_true")
    parser.add_argument("--resume", type=Path)
    args = parser.parse_args()
    plan_path = args.plan.resolve()
    plan_path.relative_to(ROOT / "outputs/reports/dataset/ohsome_controls_plan_v1")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    validate_plan(plan)
    if digest(Path(__file__)) != plan["runner_sha256"]:
        raise ValueError("Runner changed; prepare a new plan")
    helper = ROOT / "src/wildfire_risk_prediction/ohsome_controls.py"
    if digest(helper) != plan["helper_sha256"]:
        raise ValueError("Protocol helper changed")
    for name, sha in plan["inputs_sha256"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("Diagnostic input changed")
    completed = []
    if args.resume:
        output = args.resume.resolve()
        output.relative_to(ROOT / "outputs/reports/dataset/ohsome_controls_download_v1")
        state = json.loads((output / "state.json").read_text(encoding="utf-8"))
        if state["plan_sha256"] != digest(plan_path):
            raise ValueError("Resume plan mismatch")
        completed = state["completed"]
        ids = {q["id"]: q for q in plan["queries"]}
        if len({r["id"] for r in completed}) != len(completed):
            raise ValueError("Duplicate cached query")
        for record in completed:
            if record["id"] not in ids:
                raise ValueError("Unknown cached query")
            query = ids[record["id"]]
            if record["artifact"] != query["id"] + "." + query["kind"]:
                raise ValueError("Unexpected cached artifact path")
            artifact = output / record["artifact"]
            if digest(artifact) != record["sha256"] or artifact.stat().st_size != record["bytes"]:
                raise ValueError("Cached artifact changed")
    else:
        output = (
            ROOT
            / "outputs/reports/dataset/ohsome_controls_download_v1"
            / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
        )
    done = {r["id"] for r in completed}
    remaining = [q for q in plan["queries"] if q["id"] not in done]
    used_bytes = sum(r["bytes"] for r in completed)
    if used_bytes > plan["total_bytes_max"]:
        raise ValueError("Cached bytes exceed budget")
    if args.plan_only:
        print(
            json.dumps(
                {
                    "status": "offline_no_key_no_network",
                    "plan_sha256": digest(plan_path),
                    "new_requests_remaining": len(remaining),
                    "cached_requests": len(done),
                    "remaining_byte_budget": plan["total_bytes_max"] - used_bytes,
                }
            )
        )
        return
    if not remaining:
        print("Tum sinirli yanitlar zaten mevcut; yeni istek yapilmadi.")
        return
    key = prompt_key()
    output.mkdir(parents=True, exist_ok=args.resume is not None)
    state = {
        "plan_sha256": digest(plan_path),
        "started_at_utc": datetime.now(UTC).isoformat(),
        "completed": completed,
        "status": "in_progress",
        "attempted_new_requests": 0,
        "producer_sha256": digest(Path(__file__)),
        "helper_sha256": digest(helper),
        "model_or_label_or_final_merge": False,
    }

    def checkpoint():
        state["updated_at_utc"] = datetime.now(UTC).isoformat()
        temporary = output / "state.pending.json"
        temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output / "state.json")

    checkpoint()
    deadline = time.monotonic() + plan["deadline_seconds"]
    opener = build_opener(NoRedirect())
    for query in remaining:
        if time.monotonic() >= deadline:
            state["status"] = "stopped_at_time_budget"
            checkpoint()
            break
        state["attempted_new_requests"] += 1
        checkpoint()
        print("Kontrol:", query["id"], flush=True)
        request = Request(
            query["endpoint"],
            data=json.dumps(query["body"]).encode(),
            method="POST",
            headers={"Authorization": key, "Content-Type": "application/json"},
        )
        try:
            with opener.open(request, timeout=plan["socket_timeout_seconds"]) as response:
                if response.status != 200:
                    raise ValueError("Unsuccessful HTTP status")
                cap = min(query["response_bytes_max"], plan["total_bytes_max"] - used_bytes)
                chunks, length = [], 0
                while True:
                    if time.monotonic() >= deadline:
                        raise TimeoutError("Time budget")
                    chunk = response.read(min(65536, cap - length + 1))
                    if not chunk:
                        break
                    chunks.append(chunk)
                    length += len(chunk)
                    if length > cap:
                        raise ValueError("Byte budget")
                raw = b"".join(chunks)
                result = validate_payload(raw, query, key)
                quota = {
                    name: response.headers.get(name)
                    for name in (
                        "x-ratelimit-remaining",
                        "x-ratelimit-reset",
                    )
                }
                if any(key in str(v) for v in quota.values()):
                    raise ValueError("Credential in quota metadata")
            artifact = output / (query["id"] + "." + query["kind"])
            with artifact.open("xb") as stream:
                stream.write(raw)
            used_bytes += len(raw)
            completed.append(
                {
                    "id": query["id"],
                    "artifact": artifact.name,
                    "sha256": digest(artifact),
                    "bytes": len(raw),
                    "received_at_utc": datetime.now(UTC).isoformat(),
                    "response_checks": result,
                    "quota_headers": quota,
                }
            )
            checkpoint()
        except HTTPError as error:
            state["status"] = "stopped_HTTP_" + str(error.code)
            checkpoint()
            break
        except (URLError, TimeoutError, ValueError, OSError):
            state["status"] = "stopped_network_or_response_check"
            checkpoint()
            break
        time.sleep(0.5)
    else:
        state["status"] = "transfer_complete_not_geometric_or_feature_acceptance"
        checkpoint()
    print(state["status"])
    print("Sonuc klasoru:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
