"""Generate a small, attributed place index from the downloaded GeoNames TR dump."""

import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PROVINCES = {"07": "Antalya", "32": "Mersin", "35": "İzmir", "48": "Muğla"}
SOURCE = "https://download.geonames.org/export/dump/TR.zip"
EXPECTED_SHA256 = "35653ccfb2488072bcd51c3f7db8e159291da2db039fa8996a6b69e79582f60c"


def main():
    archive = ROOT / "outputs/cache/geonames/TR.zip"
    source_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
    if source_hash != EXPECTED_SHA256:
        raise ValueError("Unexpected GeoNames archive")
    with ZipFile(archive) as raw, io.TextIOWrapper(raw.open("TR.txt"), encoding="utf-8") as source:
        rows = [row for row in csv.reader(source, delimiter="\t") if row[10] in PROVINCES]
    seats = {(row[10], row[11]) for row in rows if row[7] == "PPLA2"}
    places = {}
    for row in rows:
        identifier, name, ascii_name = row[:3]
        latitude, longitude = (float(value) for value in row[4:6])
        kind, province, district = row[7], row[10], row[11]
        if kind == "ADM2" and (province, district) in seats:
            continue
        if kind not in {"PPLA", "PPLA2", "ADM2"} and not (kind == "PPL" and int(row[14]) >= 5000):
            continue
        name = name.removesuffix(" İlçesi")
        priority = {"PPLA": 0, "PPLA2": 1, "ADM2": 2}.get(kind, 3)
        key = (province, name.casefold())
        if key in places and places[key]["priority"] <= priority:
            continue
        places[key] = {
            "id": int(identifier),
            "name": name,
            "ascii_name": ascii_name.removesuffix(" Ilcesi"),
            "province": PROVINCES[province],
            "kind": kind,
            "latitude": latitude,
            "longitude": longitude,
            "priority": priority,
        }
    target = ROOT / "web/forest-planner/places.json"
    target.write_text(
        json.dumps(
            {
                "source": SOURCE,
                "source_sha256": source_hash,
                "license": "CC BY 4.0",
                "places": sorted(
                    places.values(), key=lambda row: (row["priority"], row["name"], row["province"])
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"{len(places)} place references")


if __name__ == "__main__":
    main()
