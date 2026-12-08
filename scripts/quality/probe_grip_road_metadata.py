"""Two bounded anonymous metadata queries; no road geometries or large archives."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = (
    "https://services.arcgis.com/iQ1dY19aHwbSDYIF/arcgis/rest/services/"
    "GRIP4_region5/FeatureServer/6/query"
)


def main():
    output = (
        ROOT
        / "outputs/reports/dataset/grip_road_metadata_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    common = {
        "where": "1=1",
        "geometry": "28.3,37.1,28.5,37.3",
        "geometryType": "esriGeometryEnvelope",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "f": "json",
    }
    query = [
        ("count.json", {"returnCountOnly": "true"}),
        (
            "ten_attributes.json",
            {
                "outFields": "OBJECTID,GP_RTP,GP_RCY,GP_RSY,GP_RSI",
                "returnGeometry": "false",
                "resultRecordCount": "10",
                "orderByFields": "OBJECTID",
            },
        ),
    ]
    records = []
    started = time.monotonic()
    for name, options in query:
        if time.monotonic() - started > 35:
            raise TimeoutError("Metadata probe total time budget exhausted")
        url = BASE + "?" + urlencode(common | options)
        request = Request(url, headers={"User-Agent": "WildfireGraduationResearch/0.1"})
        with urlopen(request, timeout=15) as response:
            payload = response.read(32769)
            if len(payload) > 32768 or response.status != 200:
                raise ValueError("Metadata response over byte budget or unsuccessful HTTP")
        parsed = json.loads(payload)
        if "error" in parsed:
            raise ValueError("Service returned query error; no automatic retry")
        if name == "count.json" and (type(parsed.get("count")) is not int):
            raise ValueError("Missing integer count")
        if name == "ten_attributes.json":
            if len(parsed.get("features", [])) > 10:
                raise ValueError("Record limit exceeded")
            if any("geometry" in r for r in parsed.get("features", [])):
                raise ValueError("Unexpected geometry; metadata-only contract violated")
        (output / name).write_bytes(payload)
        records.append(
            {"url": url, "bytes": len(payload), "artifact": name, "sha256": digest(output / name)}
        )
    count = json.loads((output / "count.json").read_bytes())["count"]
    features = json.loads((output / "ten_attributes.json").read_bytes()).get("features", [])
    years = [r["attributes"].get("GP_RSY") for r in features]
    receipt = {
        "version": "grip_road_metadata_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "producer_sha256": digest(Path(__file__)),
        "queries": records,
        "probe_bbox_lonlat": [28.3, 37.1, 28.5, 37.3],
        "count_of_mapped_features_intersecting_bbox": count,
        "attribute_sample_size": len(features),
        "sample_road_year_field_values": years,
        "source_year_is_construction_or_publication_date_verified": False,
        "licence_and_full_four_province_coverage_admitted": False,
        "road_geometry_downloaded": False,
        "new_feature_or_label_created": False,
    }
    (output / "readback.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(output.relative_to(ROOT)),
                "count": count,
                "sample_size": len(features),
                "sample_year_fields": years,
                "total_bytes": sum(r["bytes"] for r in records),
            }
        )
    )


if __name__ == "__main__":
    main()
