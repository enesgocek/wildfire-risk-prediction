"""Anonymous official catalogue comparison; never download Requester Pays assets."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import requests

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
API = "https://landsatlook.usgs.gov/stac-server"


def main():
    output = (
        ROOT
        / "outputs/reports/dataset/official_landsat_freshness_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    records = []

    def get(name, url, params):
        body = bytearray()
        with requests.get(
            url, params=params, timeout=(5, 15), stream=True, allow_redirects=False
        ) as response:
            if response.status_code != 200:
                raise RuntimeError("http_non_200_no_retry")
            for chunk in response.iter_content(16384):
                if len(body) + len(chunk) > 1048576 or time.monotonic() - start > 45:
                    raise RuntimeError("metadata_budget_stop")
                body.extend(chunk)
        (output / name).write_bytes(body)
        records.append(
            {
                "url": url,
                "params": params,
                "file": name,
                "sha256": digest(output / name),
                "bytes": len(body),
                "retrieved_at_utc": datetime.now(UTC).isoformat(),
            }
        )
        return json.loads(body)

    result = {
        "records": records,
        "max_requests": 2,
        "max_response_bytes": 1048576,
        "producer_sha256": digest(Path(__file__)),
        "raster_or_paid_asset_requested": False,
        "2025_requested": False,
        "model_execution": False,
    }
    try:
        collection_data = get("collections.json", API + "/collections", {})
        ids = [c["id"] for c in collection_data["collections"]]
        if "landsat-c2l2-sr" not in ids:
            raise RuntimeError("expected_surface_reflectance_collection_not_declared")
        data = get(
            "search.json",
            API + "/search",
            {
                "collections": "landsat-c2l2-sr",
                "bbox": "28.294178,37.087574,28.345999,37.136482",
                "datetime": "2026-10-10T00:00:00Z/2026-12-09T00:00:00Z",
                "limit": 30,
                "sortby": "-datetime",
            },
        )
        result["surface_reflectance_collection"] = "landsat-c2l2-sr"
        result["returned_features"] = len(data.get("features", []))
        result["status"] = "official_metadata_saved_pending_compatibility_review"
    except Exception as exc:
        result.update(
            status="stopped_no_retry",
            reason=str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__,
        )
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print(result["status"], result.get("returned_features"), result.get("reason"))


if __name__ == "__main__":
    main()
