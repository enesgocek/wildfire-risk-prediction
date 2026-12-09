"""Bounded anonymous WMS query-layer probe; never model inference or admission."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET

import requests

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
ENDPOINT = "https://maps.effis.emergency.copernicus.eu/gwis/wms"
CLIENT_DAY = "2026-12-09"
VALID_DAY = "2026-12-10"
LAYER = "ecmwf.query"


def main():
    output = (
        ROOT
        / "outputs/reports/dataset/fire_weather_gwis_point_probe_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    result = {
        "version": "fire_weather_gwis_point_probe_v1",
        "client_day": CLIENT_DAY,
        "requested_valid_day": VALID_DAY,
        "endpoint": ENDPOINT,
        "anonymous_public_requests": True,
        "max_requests": 2,
        "requests_started": 0,
        "max_metadata_bytes": 2097152,
        "max_point_response_bytes": 262144,
        "max_elapsed_seconds": 50,
        "sample_longitude": 28.3,
        "sample_latitude": 37.1,
        "producer_sha256": digest(Path(__file__)),
        "artifacts_sha256": {},
        "numeric_forecast_admitted": False,
        "model_execution": False,
        "2025_values_requested": False,
    }

    def fetch(params, limit):
        if result["requests_started"] >= 2 or time.monotonic() - started > 45:
            raise RuntimeError("request_or_time_budget_stop")
        result["requests_started"] += 1
        body = bytearray()
        with requests.get(
            ENDPOINT, params=params, timeout=(5, 15), stream=True, allow_redirects=False
        ) as response:
            result.setdefault("http_statuses", []).append(response.status_code)
            if response.status_code != 200:
                raise RuntimeError("non_200_no_retry")
            content_type = response.headers.get("Content-Type", "")
            for chunk in response.iter_content(16384):
                if len(body) + len(chunk) > limit or time.monotonic() - started > 50:
                    raise RuntimeError("byte_or_time_budget_stop")
                body.extend(chunk)
        return bytes(body), content_type

    def save(name, body):
        (output / name).write_bytes(body)
        result["artifacts_sha256"][name] = digest(output / name)

    try:
        metadata, _ = fetch(
            {"SERVICE": "WMS", "REQUEST": "GetCapabilities", "VERSION": "1.3.0"}, 2097152
        )
        save("capabilities.xml", metadata)
        root = ET.fromstring(metadata)
        ns = {"w": "http://www.opengis.net/wms"}
        layers = [
            layer
            for layer in root.findall(".//w:Layer", ns)
            if layer.findtext("w:Name", namespaces=ns) == LAYER
        ]
        if len(layers) != 1 or layers[0].get("queryable") != "1":
            raise RuntimeError("query_layer_not_declared_queryable_stop")
        dimension = layers[0].find("w:Dimension[@name='time']", ns)
        result["layer_default_time"] = dimension.get("default") if dimension is not None else None
        params = {
            "SERVICE": "WMS",
            "VERSION": "1.1.1",
            "REQUEST": "GetFeatureInfo",
            "LAYERS": LAYER,
            "QUERY_LAYERS": LAYER,
            "STYLES": "",
            "SRS": "EPSG:4326",
            "BBOX": "28.2,37.0,28.4,37.2",
            "WIDTH": 101,
            "HEIGHT": 101,
            "X": 50,
            "Y": 50,
            "INFO_FORMAT": "text/html",
            "FORMAT": "image/png",
            "FEATURE_COUNT": 1,
            "TIME": VALID_DAY,
        }
        result["point_request_parameters"] = params
        body, content_type = fetch(params, 262144)
        save("point_response.html", body)
        result.update(
            {
                "point_content_type": content_type,
                "point_bytes": len(body),
                "status": "point_response_received_pending_semantic_review",
            }
        )
    except Exception as exc:
        result.update(
            {
                "status": "probe_stopped_no_retry",
                "stop_reason": str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__,
            }
        )
    result["retrieved_at_utc"] = datetime.now(UTC).isoformat()
    result["elapsed_seconds"] = time.monotonic() - started
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print(
        json.dumps(
            {
                k: result.get(k)
                for k in (
                    "status",
                    "requests_started",
                    "http_statuses",
                    "point_content_type",
                    "point_bytes",
                    "stop_reason",
                )
            }
        )
    )


if __name__ == "__main__":
    main()
