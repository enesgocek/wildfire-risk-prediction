"""Read only the two public metadata links advertised by the observed GWIS WMS."""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from xml.etree import ElementTree as ET

import requests

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
CAP = ROOT / (
    "outputs/reports/dataset/fire_weather_gwis_point_probe_v1/"
    "20261209T142154Z_0f6739cd/capabilities.xml"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No access. --run reads at most two public metadata documents, 2 MiB/45 seconds.")
        return
    assert digest(CAP) == "c3f1d8c7afd378fa683c9531a8378dae1fdb856b0e223a6b2f702a9e3429aac2"
    cap = CAP.read_bytes()
    assert b"<!ENTITY" not in cap.upper()
    tree = ET.fromstring(cap)
    ns = {"w": "http://www.opengis.net/wms"}
    advertised = []
    for layer in tree.findall(".//w:Layer", ns):
        name = layer.findtext("w:Name", namespaces=ns)
        if name in ("ecmwf.fwi", "ecmwf.query"):
            link = layer.find("w:MetadataURL/w:OnlineResource", ns)
            advertised.append((name, link.get("{http://www.w3.org/1999/xlink}href")))
    assert len(advertised) == 2
    output = (
        ROOT
        / "outputs/reports/dataset/fire_weather_time_metadata_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    started, records, stop = time.monotonic(), [], None
    try:
        for name, url in advertised:
            assert url.startswith("https://maps.effis.emergency.copernicus.eu/gwis?")
            body = bytearray()
            row = {"layer": name, "url": url}
            records.append(row)
            with requests.get(url, stream=True, timeout=(5, 10), allow_redirects=False) as response:
                row["http_status"] = response.status_code
                if response.status_code != 200:
                    raise RuntimeError("non_200_no_retry")
                row["headers"] = {
                    key: response.headers.get(key)
                    for key in ("Content-Type", "Date", "Last-Modified", "Age")
                }
                for chunk in response.iter_content(16384):
                    if len(body) + len(chunk) > 1048576 or time.monotonic() - started > 45:
                        raise RuntimeError("byte_or_time_limit")
                    body.extend(chunk)
            row["bytes"] = len(body)
            artifact = output / (name + ".xml")
            artifact.write_bytes(body)
            row["artifact_sha256"] = digest(artifact)
            assert b"<!ENTITY" not in body.upper()
            document = ET.fromstring(body)
            wanted = {
                "dateStamp",
                "CI_Date",
                "TimePeriod",
                "TimeInstant",
                "temporalElement",
                "abstract",
                "title",
            }
            row["selected_metadata"] = [
                {"element": node.tag.split("}")[-1], "text": " ".join(node.itertext()).strip()}
                for node in document.iter()
                if node.tag.split("}")[-1] in wanted
            ]
    except Exception as exc:
        stop = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
    result = {
        "status": "public_metadata_received_pending_semantics" if stop is None else "stopped",
        "stop_code": stop,
        "records": records,
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "elapsed_seconds": time.monotonic() - started,
        "max_requests": 2,
        "max_response_bytes": 1048576,
        "max_seconds": 45,
        "source_capabilities_sha256": digest(CAP),
        "producer_sha256": digest(Path(__file__)),
        "model_executed": False,
        "2025_values_requested": False,
        "run_initialization_inferred_from_http_date": False,
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print(result["status"], stop, [(r["layer"], r.get("bytes")) for r in records])


if __name__ == "__main__":
    main()
