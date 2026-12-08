"""Stream one mapped-road extract in a child process bounded by the parent."""

import hashlib
import json
import multiprocessing as mp
import time
from pathlib import Path
from queue import Empty
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from wildfire_risk_prediction.ohsome_controls import NoRedirect
from wildfire_risk_prediction.ohsome_error_diagnostics import safe_error_metadata

ENDPOINT = "https://api.heigit.org/ohsome-api/v2/extraction/features.parquet"
TIMES = {"2017-12-31T00:00:00Z", "2022-01-01T00:00:00Z"}
REGIONS = {"Antalya", "Izmir", "Mersin", "Mugla"}


def validate_bulk_plan(plan):
    queries = plan["queries"]
    if len(queries) != 8 or len({q["id"] for q in queries}) != 8:
        raise ValueError("Exactly eight distinct region/snapshot queries required")
    if {(q["province"], q["body"]["time"]) for q in queries} != {
        (p, t) for p in REGIONS for t in TIMES
    }:
        raise ValueError("Unexpected province or time set")
    if plan["body_budget_bytes"] != 512 * 1024**2 or plan["wall_budget_seconds"] != 900:
        raise ValueError("Unexpected total resource budget")
    if plan["min_request_interval_seconds"] != 5 or plan["worker_wall_seconds"] != 300:
        raise ValueError("Unexpected rate or per-request budget")
    if plan["max_attempts"] != 8:
        raise ValueError("Unexpected request count")
    for query in queries:
        if query["id"] != query["province"] + "_" + query["body"]["time"][:10].replace("-", ""):
            raise ValueError("Unexpected artifact identifier")
        if query["endpoint"] != ENDPOINT or query["max_body_bytes"] != 64 * 1024**2:
            raise ValueError("Unexpected endpoint or file budget")
        body = query["body"]
        if body["aoi"] != plan["province_boxes"][query["province"]]:
            raise ValueError("Query does not match declared province extent")
        west, south, east, north = body["aoi"]
        if not (25 <= west < east <= 37 and 35 <= south < north <= 40):
            raise ValueError("Region outside study bounds")
        if (east - west) * (north - south) > 6:
            raise ValueError("Region extent unexpectedly large")
        if body["filter"] != "highway=* and geometry:line" or body["clip"] is not True:
            raise ValueError("Unexpected source filter or clipping")


def _stream_worker(query, key, destination, cap, queue):
    path = Path(destination)
    partial = path.with_suffix(".partial")
    count = 0
    outcome = {"status": "failed", "phase": "opening_response"}
    try:
        request = Request(
            ENDPOINT,
            data=json.dumps(query["body"]).encode(),
            method="POST",
            headers={"Authorization": key, "Content-Type": "application/json"},
        )
        with build_opener(NoRedirect()).open(request, timeout=270) as response:
            if response.status != 200:
                raise ValueError("Unexpected HTTP status")
            declared = response.headers.get("Content-Length")
            if declared is not None and int(declared) > cap:
                outcome["status"] = "declared_file_exceeds_budget"
            else:
                outcome["phase"] = "reading_response"
                tail, secret_tail = b"", b""
                with partial.open("xb") as stream:
                    while True:
                        block = response.read(min(65536, cap - count + 1))
                        if not block:
                            break
                        count += len(block)
                        if count > cap:
                            raise ValueError("File byte budget exceeded")
                        if count == len(block) and not block.startswith(b"PAR1"):
                            raise ValueError("Not Parquet")
                        if key.encode() in secret_tail + block:
                            raise ValueError("Credential echo")
                        secret_tail = (secret_tail + block)[-len(key) :]
                        tail = (tail + block)[-4:]
                        stream.write(block)
                if count < 12 or tail != b"PAR1":
                    raise ValueError("Incomplete Parquet")
                if path.exists():
                    raise ValueError("Refusing to overwrite artifact")
                partial.rename(path)
                with path.open("rb") as stream:
                    sha = hashlib.file_digest(stream, "sha256").hexdigest()
                outcome.update(
                    status="downloaded_not_feature_admitted", phase="complete", sha256=sha
                )
    except HTTPError as error:
        outcome.update(status="HTTP_" + str(error.code), safe_http_error=safe_error_metadata(error))
        count += 4097  # Conservative upper bound for the safe error-prefix read.
    except Exception as error:
        outcome.update(status="network_or_response_failure", exception_type=type(error).__name__)
        if partial.exists() and outcome.get("exception_type") == "ValueError":
            partial.unlink()  # Invalid/echoed content is not retained as a source artifact.
    outcome["body_budget_consumed_upper_bound"] = count
    outcome["partial_file_bytes"] = partial.stat().st_size if partial.exists() else 0
    queue.put(outcome)


def bounded_download(query, key, path, cap, timeout, context=None):
    """Only this function's own child is terminated on expiry; no global process operations."""
    path = Path(path)
    if path.exists() or path.with_suffix(".partial").exists():
        raise ValueError("Existing artifact requires review; refusing overwrite")
    context = context or mp.get_context("spawn")
    queue = context.Queue()
    child = context.Process(
        target=_stream_worker, args=(query, key, str(path), cap, queue), daemon=True
    )
    started = time.monotonic()
    child.start()
    try:
        child.join(timeout)
        if child.is_alive():
            child.terminate()
            child.join(10)
            if child.is_alive():
                child.kill()
                child.join(10)
            return {
                "status": "stopped_worker_time_budget",
                "phase": "worker_terminated",
                "body_budget_consumed_upper_bound": cap + 1,
                "elapsed_seconds": time.monotonic() - started,
            }
        try:
            result = queue.get(timeout=2)
        except Empty:
            result = {
                "status": "stopped_worker_without_report",
                "phase": "child_exit",
                "body_budget_consumed_upper_bound": cap + 1,
            }
        result["elapsed_seconds"] = time.monotonic() - started
        return result
    finally:
        if child.is_alive():
            child.terminate()
            child.join(10)
        queue.close()
