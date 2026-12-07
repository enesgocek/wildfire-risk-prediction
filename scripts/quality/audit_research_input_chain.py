"""Refresh integrity of the existing experimental cohort's 3,670 input files."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
SOURCE = BASE / "source_calendar_feature_review_v1/20261121T164603Z_741c2896"


def main():
    start = time.monotonic()
    out = (
        BASE
        / "research_input_chain_refresh_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    receipt = SOURCE / "readback.json"
    expected = "b718ed5d7ff492ddaf6d5217e7f88b3f62a6024a9d2138f4225154b3e3576040"
    if digest(receipt) != expected:
        raise ValueError("Existing source receipt changed")
    original = json.loads(receipt.read_bytes())
    files, total = [], 0
    for name, sha in original["input_sha256"].items():
        if time.monotonic() - start > 900:
            raise TimeoutError("Local integrity review exceeded its limit; no acceptance")
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or path.is_symlink():
            raise ValueError("Invalid retained input path")
        # Only named, already-public scientific dependencies; never scan account stores.
        if not name.startswith(("configs/", "scripts/", "src/", "outputs/", "data/")):
            raise ValueError("Input outside scientific dependency roots")
        actual = digest(path)
        if actual != sha:
            raise ValueError("Retained input changed: " + name)
        size = path.stat().st_size
        total += size
        files.append({"path": name, "bytes": size, "sha256": actual})
        if len(files) % 500 == 0:
            print("Inputs verified:", len(files), flush=True)
    for month, item in original["month_receipts"].items():
        if month[:4] not in {"2018", "2019", "2020", "2021", "2022"}:
            raise ValueError("Unexpected scientific period")
        if digest(SOURCE / item["path"]) != item["sha256"]:
            raise ValueError("Month receipt changed")
    (out / "verified_inputs.json").write_text(json.dumps(files, indent=2) + "\n", encoding="utf-8")
    result = {
        "status": "existing_cohort_input_hashes_refreshed_not_final_part_acceptance",
        "analysis_date": "2026-12-07",
        "source_receipt_sha256": expected,
        "files": len(files),
        "bytes_hashed": total,
        "month_receipts": len(original["month_receipts"]),
        "elapsed_seconds": time.monotonic() - start,
        "new_scientific_values_extracted_or_merged": False,
        "raw_source_reprocessing_or_final_2018_2023_review": False,
        "producer_sha256": digest(Path(__file__)),
        "verified_inputs_sha256": digest(out / "verified_inputs.json"),
    }
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix(), flush=True)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
