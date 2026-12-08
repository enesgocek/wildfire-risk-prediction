"""Audit cumulative continuation and explicitly retain the catalog-ledger limitation."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
FIRST = BASE / "four_cell_2024_diagnostic_v1/20261208T131616Z_2cc8ad64"
LAST = BASE / "four_cell_2024_continuation_v1/20261208T131957Z_cdf30f9c"


def main():
    a, b = [json.loads((p / "readback.json").read_bytes()) for p in (FIRST, LAST)]
    la, lb = [json.loads((p / "network_checkpoint.json").read_bytes()) for p in (FIRST, LAST)]
    da, db = [json.loads((p / "execution.json").read_bytes()) for p in (FIRST, LAST)]
    assert da["original_probe_start_utc"] == db["original_probe_start_utc"]
    assert db["prior_probe_body_bytes"] == a["body_bytes"]
    assert db["prior_probe_request_attempts"] == a["HTTP_attempts"]
    for name in a["complete_scene_arrays"]:
        assert digest(FIRST / name) == digest(LAST / name)
    records = la["ledger"] + lb["ledger"]
    assert [r["request"] for r in records] == list(range(5, b["HTTP_attempts"] + 1))
    missing = b["body_bytes"] - sum(r["bytes"] for r in records)
    assert missing == 1552982
    out = (
        BASE
        / "four_cell_2024_chain_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    result = dict(
        status="resume_identity_and_cumulative_counters_verified_with_catalog_ledger_gap",
        first_readback_sha256=digest(FIRST / "readback.json"),
        last_readback_sha256=digest(LAST / "readback.json"),
        producer_sha256=digest(Path(__file__)),
        same_absolute_deadline=True,
        retained_arrays=len(a["complete_scene_arrays"]),
        new_arrays=len(b["complete_scene_arrays"]) - len(a["complete_scene_arrays"]),
        body_bytes=b["body_bytes"],
        HTTP_attempts=b["HTTP_attempts"],
        detailed_request_records_present=[5, b["HTTP_attempts"]],
        catalog_requests_1_to_4_detail_not_retained=True,
        catalog_bytes_from_counter_difference=missing,
        complete_per_request_ledger_verified=False,
        limitation=(
            "Catalog parent ledger was superseded by the raster subprocess ledger; "
            "aggregate counters include the catalog, individual four responses "
            "were not retained."
        ),
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
