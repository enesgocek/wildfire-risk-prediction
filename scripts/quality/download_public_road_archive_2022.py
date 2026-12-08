"""Resume ETag-guarded ranges of one public, historical OSM file."""

import argparse
import json
import shutil
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.ohsome_controls import NoRedirect
from wildfire_risk_prediction.public_road_archive_2022 import (
    CHUNK,
    ETAG,
    SIZE,
    URL,
    pbf_header,
    validate_pbf_framing,
    validate_range,
    write_json,
)

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    parser.add_argument("--resume")
    args = parser.parse_args()
    plan_path = (ROOT / args.plan).resolve()
    if not plan_path.is_relative_to(ROOT):
        raise ValueError("Plan outside project")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if (
        plan["url"] != URL
        or plan["expected_bytes"] != SIZE
        or plan["etag"] != ETAG
        or plan["new_requests_max"] != 64
        or plan["chunk_bytes_max"] != CHUNK
        or plan["window_seconds"] != 900
        or plan["previous_received_bytes"] != 256_108_985
        or plan["combined_body_cap_bytes"] != 768 * 1024**2
    ):
        raise ValueError("Unexpected archive contract")
    for name, sha in {**plan["code_pins"], **plan["prior_state_pins"]}.items():
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != sha:
            raise ValueError("Pinned source changed")
    if shutil.disk_usage(ROOT).free < 4 * 1024**3:
        raise ValueError("Insufficient disk reserve for archive and parsing")
    base = ROOT / "outputs/reports/dataset/public_road_archive_2022_download_v1"
    if args.resume:
        output = (ROOT / args.resume).resolve()
        if not output.is_relative_to(base):
            raise ValueError("Unexpected resume directory")
        state = json.loads((output / "state.json").read_text(encoding="utf-8"))
        if state["plan_sha256"] != digest(plan_path):
            raise ValueError("Resume plan changed")
    else:
        output = base / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
        output.mkdir(parents=True, exist_ok=False)
        state = {
            "version": "public_road_archive_2022_download_v1",
            "plan_sha256": digest(plan_path),
            "status": "started",
            "requests": [],
            "source_admitted": False,
            "private_key_used": False,
            "labels_training_or_final_merge": False,
        }
    part = output / "turkey-220101.osm.pbf.partial"
    final = output / "turkey-220101.osm.pbf"
    if final.exists():
        if state.get("sha256") != digest(final):
            raise ValueError("Completed archive changed")
        print("Zaten tamamlandi:", output.relative_to(ROOT))
        return
    if args.resume and part.exists() and state.get("partial_sha256") != digest(part):
        raise ValueError("Partial archive changed")
    started = time.monotonic()
    consecutive_failures = 0
    opener = build_opener(NoRedirect())
    while (part.stat().st_size if part.exists() else 0) < SIZE:
        if len(state["requests"]) >= 64 or time.monotonic() - started >= 900:
            state["status"] = "stopped_request_or_window_budget"
            break
        offset = part.stat().st_size if part.exists() else 0
        end = min(SIZE - 1, offset + CHUNK - 1)
        record = {
            "start": offset,
            "end": end,
            "reserved_body_bytes": end - offset + 2,
            "status": "reserved_before_request",
        }
        state["requests"].append(record)
        write_json(output / "state.json", state)
        request = Request(
            URL,
            headers={
                "Range": f"bytes={offset}-{end}",
                "If-Match": ETAG,
                "Accept-Encoding": "identity",
            },
        )
        try:
            with opener.open(request, timeout=10) as response:
                validate_range(response, offset, end)
                with part.open("ab") as stream:
                    received = 0
                    while received < end - offset + 1:
                        if time.monotonic() - started >= 900:
                            raise TimeoutError("Archive window exhausted")
                        block = response.read(min(65536, end - offset + 1 - received))
                        if not block:
                            raise OSError("Range body ended early")
                        received += len(block)
                        stream.write(block)
                    if response.read(1):
                        raise ValueError("Range body exceeded declared size")
            record["status"] = "range_received"
            consecutive_failures = 0
            print("Alinan bayt:", part.stat().st_size, "/", SIZE, flush=True)
        except HTTPError as error:
            record.update(status="stopped_HTTP", http_status=int(error.code))
            state["status"] = "stopped_HTTP_without_retry"
            break
        except (OSError, TimeoutError) as error:
            record.update(status="transport_interrupted", exception_type=type(error).__name__)
            state["status"] = "bounded_range_continuation"
            consecutive_failures += 1
            if consecutive_failures >= 3:
                state["status"] = "stopped_three_transport_failures"
                break
            # Only preserve bytes already written in the verified range; a new
            # request resumes exactly there. All attempts reserve their full cap.
        except ValueError:
            record["status"] = "stopped_range_validation"
            state["status"] = "stopped_range_validation"
            break
        write_json(output / "state.json", state)
    if part.exists():
        state["partial_sha256"] = digest(part)
        state["file_bytes"] = part.stat().st_size
    if (
        part.exists()
        and part.stat().st_size == SIZE
        and state["requests"][-1]["status"] == "range_received"
    ):
        with part.open("rb") as stream:
            header = pbf_header(stream.read(65536))
        if header != plan["osm_header"]:
            raise ValueError("Archive header differs from the verified prefix")
        state["pbf_framing"] = validate_pbf_framing(part)
        part.rename(final)
        state.update(
            status="archive_received_not_feature_acceptance",
            sha256=digest(final),
            elapsed_seconds=time.monotonic() - started,
            osm_header=header,
        )
    write_json(output / "state.json", state)
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print(state["status"], flush=True)


if __name__ == "__main__":
    main()
