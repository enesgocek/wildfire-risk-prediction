"""One bounded public WMS metadata request; no rasters, point values or model fit."""

import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET

import requests

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
POLICY = ROOT / "configs/forest_conditions_product_direction_v1.json"


def main():
    policy = json.loads(POLICY.read_bytes())
    assert policy["status"] == "product_direction_selected_dataset_and_methods_not_yet_admitted"
    endpoint = policy["layers"]["fire_weather"]["public_wms_candidate"]
    assert endpoint == "https://maps.effis.emergency.copernicus.eu/effis"
    out = (
        BASE
        / "fire_weather_service_metadata_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    started = time.monotonic()
    result = dict(
        date="2026-12-08",
        endpoint=endpoint,
        request_count=1,
        metadata_only=True,
        point_or_raster_values_requested=False,
        closed_test_scientific_values_loaded=False,
        model_execution=False,
        policy_sha256=digest(POLICY),
        producer_sha256=digest(Path(__file__)),
        byte_limit=2097152,
        elapsed_limit_seconds=45,
    )
    body = bytearray()
    try:
        with requests.get(
            endpoint,
            params={"SERVICE": "WMS", "REQUEST": "GetCapabilities", "VERSION": "1.3.0"},
            timeout=25,
            stream=True,
            allow_redirects=False,
        ) as r:
            result["http_status"] = r.status_code
            if r.status_code != 200:
                raise RuntimeError("access_stopped_no_retry")
            for chunk in r.iter_content(16384):
                if len(body) + len(chunk) > result["byte_limit"] or time.monotonic() - started > 45:
                    raise RuntimeError("metadata_budget_stop")
                body.extend(chunk)
        root = ET.fromstring(body)
        if root.tag.split("}")[-1] not in ("WMS_Capabilities", "WMT_MS_Capabilities"):
            raise RuntimeError("not_WMS_capabilities_no_retry")
        ns = {"w": "http://www.opengis.net/wms"} if root.tag.startswith("{") else {}
        pref = "w:" if ns else ""
        layers = []
        for layer in root.findall(".//" + pref + "Layer", ns):
            name = layer.findtext(pref + "Name", default="", namespaces=ns)
            if name and ("fwi" in name.lower() or "ffmc" in name.lower()):
                layers.append(
                    dict(
                        name=name,
                        queryable=layer.get("queryable"),
                        title=layer.findtext(pref + "Title", default="", namespaces=ns),
                        dimensions=[
                            dict(
                                name=d.get("name"),
                                default=d.get("default"),
                                text=(d.text or "").strip(),
                            )
                            for d in layer.findall(pref + "Dimension", ns)
                        ],
                    )
                )
        (out / "capabilities.xml").write_bytes(body)
        (out / "candidate_layers.json").write_text(
            json.dumps(layers, indent=2) + "\n", encoding="utf-8"
        )
        result.update(
            status="capabilities_received_not_numeric_forecast_admission",
            candidate_layer_count=len(layers),
            candidate_layer_names=[v["name"] for v in layers],
            artifacts_sha256={
                "capabilities.xml": hashlib.sha256(body).hexdigest(),
                "candidate_layers.json": digest(out / "candidate_layers.json"),
            },
        )
    except Exception as exc:
        result.update(
            status="metadata_probe_stopped",
            stop_reason=str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__,
        )
    result.update(
        body_bytes_read=len(body),
        elapsed_seconds=time.monotonic() - started,
        numeric_forecast_admitted=False,
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
