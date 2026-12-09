"""Check EFFIS numeric access on its advertised dates without admitting classes."""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import build_opener
from uuid import uuid4
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

from scripts.web.serve_forest_planner import ROOT
from wildfire_risk_prediction.atlas_weather import FixedEndpoint
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.fire_weather_service import parse_indices, point_parameters

ENDPOINT = "https://maps.effis.emergency.copernicus.eu/gwis/wms"
POINTS = {
    "Antalya": (30.6, 37.05),
    "Izmir": (27.1, 38.35),
    "Mersin": (34.5, 36.9),
    "Mugla": (28.3, 37.1),
}
ZONE = ZoneInfo("Europe/Istanbul")


def catalog(path):
    raw = path.read_bytes()
    if len(raw) > 4 * 1024**2 or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("Unexpected WMTS catalog")
    for layer in ElementTree.fromstring(raw).findall(".//{*}Contents/{*}Layer"):
        if layer.findtext("{*}Identifier") == "ecmwf.fwi":
            dimensions = {d.findtext("{*}Identifier"): d for d in layer.findall("{*}Dimension")}
            time = dimensions["time"]
            values = [v.text for v in time.findall("{*}Value")]
            return {
                "sha256": digest(path),
                "dimensions": sorted(dimensions),
                "default": time.findtext("{*}Default"),
                "value_count": len(values),
                "latest_listed": values[-1],
            }, set(values)
    raise ValueError("Expected FWI layer not found")


def read_point(point_day):
    name, coords, day, out = point_day
    entry = {"province": name, "requested_catalog_day": day}
    params = point_parameters(*coords, day)
    try:
        with build_opener(FixedEndpoint()).open(
            f"{ENDPOINT}?{urlencode(params)}", timeout=5
        ) as response:
            body = response.read(8193)
            if len(body) > 8192 or response.headers.get_content_type() != "text/html":
                raise ValueError("unexpected_point_response")
            entry["source_last_modified"] = response.headers.get("Last-Modified")
        path = out / f"{name}_{day}.html"
        path.write_bytes(body)
        entry["point_response_sha256"] = digest(path)
        entry["point_response_bytes"] = len(body)
        entry["indices"] = parse_indices(body.decode("utf-8"))
        entry["state"] = "numeric_point_unverified_run"
    except (URLError, OSError, ValueError) as err:
        entry["state"] = "unavailable"
        entry["error_type"] = type(err).__name__
    entry["retrieved_at_utc"] = datetime.now(UTC).isoformat()
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        return
    source = ROOT / "outputs/cache/atlas_effis_metadata/wmts-capabilities.xml"
    inventory, dates = catalog(source)
    now = datetime.now(UTC)
    start = now.astimezone(ZONE).date()
    days = [(start + timedelta(days=step)).isoformat() for step in range(7)]
    out = (
        ROOT
        / "outputs/reports/dataset/atlas_effis_week_v1"
        / (now.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    pairs = [
        (province, coords, day, out)
        for day in days
        if day in dates
        for province, coords in POINTS.items()
    ]
    with ThreadPoolExecutor(max_workers=2) as executor:
        records = list(executor.map(read_point, pairs))
    summary = {
        "catalog": inventory,
        "requested_days": days,
        "records": records,
        "requests": len(pairs),
        "complete_numeric": sum("indices" in item for item in records),
        "source_run_verified": False,
        "source_publication_verified": False,
        "source_local_valid_time_verified_from_response": False,
        "production_admission": False,
    }
    (out / "readback.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT))
    print(inventory, summary["requests"], summary["complete_numeric"])


if __name__ == "__main__":
    main()
