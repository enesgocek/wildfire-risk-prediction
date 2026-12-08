"""Inspect an unauthenticated historical file before its bounded acquisition."""

from datetime import UTC, datetime
from pathlib import Path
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
    prior_received_bytes,
    validate_range,
    write_json,
)

ROOT = Path(__file__).resolve().parents[2]
PRIOR = [
    "outputs/reports/dataset/road_regional_download_v1/20261208T202111Z_84fdfc1b/state.json",
    "outputs/reports/dataset/road_regional_diagnostic_v2/20261208T202843Z_d5733cd4/state.json",
    "outputs/reports/dataset/road_tiled_download_v1/20261208T223007Z_e3b10662/state.json",
    "outputs/reports/dataset/public_road_archive_download_v1/20261208T224515Z_81bfe1d7/state.json",
]


def main():
    import json

    prior = [json.loads((ROOT / name).read_text(encoding="utf-8")) for name in PRIOR]
    spent = prior_received_bytes(prior)
    if spent != 256_108_985 or spent + 64 * (CHUNK + 1) + 1024**2 > 768 * 1024**2:
        raise ValueError("Combined body budget mismatch")
    opener = build_opener(NoRedirect())
    with opener.open(Request(URL, method="HEAD"), timeout=20) as response:
        if response.status != 200 or int(response.headers["Content-Length"]) != SIZE:
            raise ValueError("Public archive size changed")
        if response.headers.get("ETag") != ETAG:
            raise ValueError("Public archive identity changed")
        modified = response.headers.get("Last-Modified")
    request = Request(
        URL, headers={"Range": "bytes=0-65535", "If-Match": ETAG, "Accept-Encoding": "identity"}
    )
    with opener.open(request, timeout=20) as response:
        validate_range(response, 0, 65535)
        prefix = response.read(65537)
    if len(prefix) != 65536:
        raise ValueError("Archive prefix size mismatch")
    header = pbf_header(prefix)
    if header["replication_timestamp_utc"] is None:
        raise ValueError("Historical source date is unknown")
    output = (
        ROOT
        / "outputs/reports/dataset/public_road_archive_2022_plan_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    (output / "header_prefix.bin").write_bytes(prefix)
    code = [
        "scripts/quality/prepare_public_road_archive_2022.py",
        "scripts/quality/download_public_road_archive_2022.py",
        "src/wildfire_risk_prediction/public_road_archive.py",
        "src/wildfire_risk_prediction/public_road_archive_2022.py",
    ]
    plan = {
        "version": "public_road_archive_2022_plan_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "url": URL,
        "expected_bytes": SIZE,
        "etag": ETAG,
        "last_modified": modified,
        "osm_header": header,
        "header_prefix_sha256": digest(output / "header_prefix.bin"),
        "code_pins": {name: digest(ROOT / name) for name in code},
        "prior_state_pins": {name: digest(ROOT / name) for name in PRIOR},
        "previous_received_bytes": spent,
        "prefix_received_bytes": 65536,
        "new_requests_max": 64,
        "chunk_bytes_max": CHUNK,
        "window_seconds": 900,
        "combined_body_cap_bytes": 768 * 1024**2,
        "public_metadata_reserve_bytes": 1024**2,
        "limits": [
            "Historical file reference date is read from OSMHeader, not its name",
            "Not identical to the old 2017-12-31 or 2022-01-01 snapshot queries",
            "Candidate source only; no year assignment, training or final merge",
            "Local SHA identifies bytes; ETag/size are not an independent publisher checksum",
        ],
    }
    write_json(output / "plan.json", plan)
    print("Plan klasoru:", output.relative_to(ROOT))
    print("OSM tarih:", header["replication_timestamp_utc"], "; bayt:", SIZE)


if __name__ == "__main__":
    main()
