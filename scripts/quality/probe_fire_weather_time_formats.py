"""Two newly evidenced public formats; no repetition of the empty ISO metadata probes."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET

import requests

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.fire_weather_service import point_parameters

ROOT = Path(__file__).resolve().parents[2]
CAP = ROOT / (
    "outputs/reports/dataset/fire_weather_gwis_point_probe_v1/"
    "20261209T142154Z_0f6739cd/capabilities.xml"
)
JS = ROOT / (
    "outputs/reports/dataset/fire_weather_viewer_public_inspection_v1/"
    "20261209T142051Z_70cc1eda/config_module.js"
)


class ReadStop(RuntimeError):
    def __init__(self, reason, bytes_read=0):
        super().__init__(reason)
        self.bytes_read = bytes_read


def read_limited(response, limit, deadline):
    """Never request more decoded body bytes than the remaining allowance."""
    size = response.headers.get("Content-Length", "")
    if size.isdigit() and int(size) > limit:
        raise ReadStop("announced_body_over_budget")
    body = bytearray()
    while True:
        if time.monotonic() >= deadline:
            raise ReadStop("body_deadline", len(body))
        remaining = limit - len(body)
        if remaining <= 0:
            # An unknown-length body exactly at the cap has not proven EOF.
            raise ReadStop("body_limit_before_confirmed_EOF", len(body))
        chunk = response.raw.read(min(16384, remaining), decode_content=True)
        if not chunk:
            return bytes(body)
        body.extend(chunk)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No access. --run permits two public requests, 2 MiB total/45 seconds.")
        return
    assert digest(CAP) == "c3f1d8c7afd378fa683c9531a8378dae1fdb856b0e223a6b2f702a9e3429aac2"
    assert digest(JS) == "de847022a380bc4902a9d85b0397e43d119edb2c27bf6d5955214b9cc8c8c23a"
    ns = {"w": "http://www.opengis.net/wms"}
    advertised = ET.fromstring(CAP.read_bytes())
    assert "application/vnd.ogc.gml" in [
        n.text for n in advertised.findall(".//w:GetFeatureInfo/w:Format", ns)
    ]
    code = JS.read_text(encoding="utf-8")
    assert "effist/wmts/1.0.0/WMTSCapabilities.xml" in code
    params = point_parameters(28.3, 37.1, "2026-12-10")
    params.update(INFO_FORMAT="application/vnd.ogc.gml", language="eng")
    plan = [
        ("point_gml", "https://maps.effis.emergency.copernicus.eu/gwis", params, 65536),
        (
            "viewer_wmts",
            "https://maps.effis.emergency.copernicus.eu/effist/wmts/1.0.0/WMTSCapabilities.xml",
            None,
            2097152,
        ),
    ]
    output = (
        ROOT
        / "outputs/reports/dataset/fire_weather_time_formats_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    start, used, records, stop = time.monotonic(), 0, [], None
    try:
        for name, url, query, limit in plan:
            if time.monotonic() - start > 30:
                raise RuntimeError("time_budget_before_request")
            record = {"name": name, "url": url, "params": query}
            records.append(record)
            with requests.get(
                url, params=query, stream=True, timeout=(5, 12), allow_redirects=False
            ) as response:
                record["http_status"] = response.status_code
                if response.status_code != 200:
                    raise RuntimeError("non_200_stop_no_retry")
                try:
                    body = read_limited(response, min(limit, 2097152 - used), start + 45)
                except ReadStop as exc:
                    used += exc.bytes_read
                    record["partial_body_bytes_read"] = exc.bytes_read
                    raise
                used += len(body)
            artifact = output / (name + ".xml")
            artifact.write_bytes(body)
            record.update(bytes=len(body), sha256=digest(artifact))
            if b"<!ENTITY" in body.upper():
                raise RuntimeError("XML_entity_rejected")
            root = ET.fromstring(body)
            if any("Exception" in n.tag.split("}")[-1] for n in root.iter()):
                raise RuntimeError("service_exception_stop_no_retry")
            if name == "point_gml":
                record["leaf_fields"] = [
                    {"name": n.tag.split("}")[-1], "value": (n.text or "").strip()}
                    for n in root.iter()
                    if len(n) == 0
                ]
            else:
                record["ECMWF_layers"] = [
                    ET.tostring(n, encoding="unicode")
                    for n in root.iter()
                    if n.tag.split("}")[-1] == "Layer"
                    and any(
                        c.tag.split("}")[-1] == "Identifier" and "ecmwf" in (c.text or "").lower()
                        for c in n
                    )
                ]
    except Exception as exc:
        stop = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
    result = dict(
        status="public_format_probe_finished_not_time_acceptance" if stop is None else "stopped",
        stop_code=stop,
        records=records,
        body_bytes=used,
        max_requests=2,
        max_body_bytes=2097152,
        max_seconds=45,
        elapsed_seconds=time.monotonic() - start,
        created_at_utc=datetime.now(UTC).isoformat(),
        input_hashes={p.relative_to(ROOT).as_posix(): digest(p) for p in (CAP, JS)},
        producer_sha256=digest(Path(__file__)),
        run_time_inferred=False,
        source_admission=False,
        model_executed=False,
        final_2025_values_requested=False,
    )
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print(result["status"], stop, "bytes", used, "requests", len(records))


if __name__ == "__main__":
    main()
