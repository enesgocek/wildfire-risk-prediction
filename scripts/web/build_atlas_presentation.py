"""Build a self-contained Orman Atlası presentation with dated local examples."""

import argparse
import json
import re
from base64 import b64encode
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.web.serve_forest_planner import ASSETS, ROOT, WEB, build_planner, load
from wildfire_risk_prediction.atlas_landscape import landscape_for_point
from wildfire_risk_prediction.atlas_monthly_cells import load_monthly_cells, monthly_view

PLACE_KEYS = {"Muğla": "mugla", "İzmir": "izmir", "Antalya": "antalya", "Mersin": "mersin"}


def data_url(path):
    mime = {".webp": "image/webp", ".png": "image/png", ".woff2": "font/woff2"}[path.suffix]
    return f"data:{mime};base64,{b64encode(path.read_bytes()).decode('ascii')}"


def snapshot(now):
    planner, profiles = build_planner(recorded_evidence=False)
    cells = load_monthly_cells(ROOT, planner.locations)
    saved = []
    places = {}
    for cell in cells.values():
        point = cell["point"]
        location = planner.locations.resolve(point["longitude"], point["latitude"])
        _, monthly = monthly_view(location, cells, now)
        if monthly is None:
            raise ValueError(f"No valid snapshot at build time for {point['name']}")
        places[PLACE_KEYS[point["name"]]] = point
        saved.append(
            {
                "point": point,
                "landscape": landscape_for_point(location, profiles),
                "monthly": monthly,
            }
        )
    if set(places) != set(PLACE_KEYS.values()):
        raise ValueError("The presentation requires the four validated sample areas")
    return {
        "snapshotDate": now.astimezone(ZoneInfo("Europe/Istanbul")).date().isoformat(),
        "places": places,
        "cells": saved,
        "directory": load(WEB / "places.json")["places"],
        "mapImage": data_url(ASSETS["/atlas.webp"]),
        "roads": load(ASSETS["/atlas-roads.json"]),
        "provinces": load(ASSETS["/atlas-provinces.json"]),
    }


def standalone_html(presentation):
    html = (WEB / "index.html").read_text(encoding="utf-8")
    leaflet_path = ASSETS["/vendor/leaflet.css"]
    leaflet_css = re.sub(
        r"url\(images/([^()]+)\)",
        lambda m: f"url('{data_url(leaflet_path.parent / 'images' / m[1])}')",
        leaflet_path.read_text(encoding="utf-8"),
    )
    atlas_css = (WEB / "style.css").read_text(encoding="utf-8")
    for asset in ("/atlas.webp", "/vendor/manrope.woff2", "/vendor/manrope-ext.woff2"):
        atlas_css = atlas_css.replace(asset, data_url(ASSETS[asset]))
    leaflet = ASSETS["/vendor/leaflet.js"].read_text(encoding="utf-8")
    leaflet = leaflet.split("//# sourceMappingURL=", 1)[0]
    planner_js = "\n".join(
        ASSETS[asset].read_text(encoding="utf-8") for asset in ("/map.js", "/app.js")
    )
    data = json.dumps(presentation, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    data = data.replace("<", "\\u003c")
    tags = {
        '<link rel="preload" href="/atlas.webp" as="image">': "",
        '<link rel="stylesheet" href="/vendor/leaflet.css">': f"<style>{leaflet_css}</style>",
        '<link rel="stylesheet" href="/style.css">': f"<style>{atlas_css}</style>",
        '<script src="/vendor/leaflet.js" defer></script>': f"<script>{leaflet}</script>",
        '<script src="/map.js" defer></script>': "",
        '<script src="/app.js" type="module"></script>': "",
    }
    for tag, replacement in tags.items():
        if html.count(tag) != 1:
            raise ValueError(f"Presentation template tag changed: {tag}")
        html = html.replace(tag, replacement)
    policy = (
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        "script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
        "img-src data:; font-src data:; connect-src 'none'\">"
    )
    html = html.replace("<head>", "<head>\n" + policy)
    html = html.replace(
        "<title>Orman Atlası · Yangına elverişlilik takvimi</title>",
        "<title>Orman Atlası · Çevrimdışı sunum</title>",
    )
    licenses = [
        ASSETS["/vendor/leaflet.js"].parents[1] / "LICENSE",
        ASSETS["/vendor/manrope.woff2"].parents[1] / "LICENSE",
    ]
    notices = "\n\n".join(path.read_text(encoding="utf-8") for path in licenses)
    notices = notices.replace("--", "—")
    return html.replace(
        "</body>",
        f"<script>window.atlasPresentation={data};\n(() => {{\n{planner_js}\n}})();</script>\n"
        f"<!-- Bundled asset licenses\n{notices}\n-->\n</body>",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "outputs/presentation/Orman-Atlasi-Sunum.html",
    )
    args = parser.parse_args()
    html = standalone_html(snapshot(datetime.now(UTC)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
