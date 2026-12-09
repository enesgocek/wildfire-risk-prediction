"""Small anonymous source availability check; no raster download or model execution."""

import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

import requests

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"


def main():
    output = (
        ROOT
        / "outputs/reports/dataset/monthly_ndmi_current_sources_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    begun = time.monotonic()
    records = []
    result = {
        "version": "monthly_ndmi_current_sources_v1",
        "client_day": "2026-12-09",
        "records": records,
        "producer_sha256": digest(Path(__file__)),
        "max_requests": 3,
        "max_response_bytes": 1048576,
        "model_execution": False,
        "raster_download": False,
        "paid_compute": False,
        "2025_data_requested": False,
        "live_model_input_admitted": False,
    }
    calls = [
        ("landsat_collection", STAC + "/collections/landsat-c2-l2", {}),
        (
            "landsat_recent_search",
            STAC + "/search",
            {
                "collections": "landsat-c2-l2",
                "bbox": "28.294178,37.087574,28.345999,37.136482",
                "datetime": "2026-10-10T00:00:00Z/2026-12-09T00:00:00Z",
                "limit": 20,
                "query": json.dumps(
                    {"platform": {"eq": "landsat-8"}, "landsat:collection_category": {"eq": "T1"}}
                ),
                "sortby": "-datetime",
            },
        ),
        (
            "weather_recent_era5_land",
            "https://archive-api.open-meteo.com/v1/archive",
            {
                "latitude": 37.1,
                "longitude": 28.3,
                "start_date": "2026-11-21",
                "end_date": "2026-12-04",
                "hourly": (
                    "temperature_2m,dew_point_2m,wind_speed_10m,"
                    "precipitation,soil_moisture_0_to_7cm"
                ),
                "models": "era5_land",
                "timezone": "GMT",
                "wind_speed_unit": "ms",
                "elevation": "nan",
                "cell_selection": "nearest",
            },
        ),
    ]
    for name, url, params in calls:
        record = {"name": name, "endpoint": url, "params": params}
        try:
            body = bytearray()
            with requests.get(
                url, params=params, timeout=(5, 15), stream=True, allow_redirects=False
            ) as response:
                record["http_status"] = response.status_code
                if response.status_code != 200:
                    raise RuntimeError("non_200_stop_no_retry")
                for chunk in response.iter_content(16384):
                    if len(body) + len(chunk) > 1048576 or time.monotonic() - begun > 65:
                        raise RuntimeError("body_or_time_budget_stop")
                    body.extend(chunk)
            payload = json.loads(body)
            for item in payload.get("features", []):
                for asset in item.get("assets", {}).values():
                    if {k.lower() for k in parse_qs(urlparse(asset.get("href", "")).query)} & {
                        "sig",
                        "token",
                        "key",
                        "apikey",
                    }:
                        raise RuntimeError("signed_asset_not_persisted")
            path = output / (name + ".json")
            path.write_bytes(body)
            record.update(
                status="response_saved_pending_compatibility_review",
                bytes=len(body),
                sha256=hashlib.sha256(body).hexdigest(),
                file=path.name,
            )
        except Exception as exc:
            record.update(
                status="stopped",
                reason=str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__,
            )
        record["retrieved_at_utc"] = datetime.now(UTC).isoformat()
        records.append(record)
        print(name, record["status"], record.get("bytes"), flush=True)
        if record["status"] == "stopped":
            break
    result["elapsed_seconds"] = time.monotonic() - begun
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
