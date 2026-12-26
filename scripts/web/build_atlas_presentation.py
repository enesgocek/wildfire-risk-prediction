"""Build a self-contained Orman Atlası presentation with dated local examples."""

import argparse
import json
import re
from base64 import b64encode
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.web.atlas_bundle import load_bundle
from scripts.web.serve_forest_planner import ASSETS, ROOT, WEB, load
from wildfire_risk_prediction.atlas_landscape import landscape_for_point
from wildfire_risk_prediction.atlas_monthly import utc

PLACE_KEYS = {"Muğla": "mugla", "İzmir": "izmir", "Antalya": "antalya", "Mersin": "mersin"}


def data_url(path):
    mime = {".webp": "image/webp", ".png": "image/png", ".woff2": "font/woff2"}[path.suffix]
    return f"data:{mime};base64,{b64encode(path.read_bytes()).decode('ascii')}"


def snapshot(now):
    planner, profiles, cells = load_bundle()
    saved = []
    places = {}
    for cell in cells.values():
        point = cell["point"]
        location = planner.locations.resolve(point["longitude"], point["latitude"])
        example = cell["example"]
        if utc(example["generated_utc"]) > now:
            continue
        monthly = {**example, "geometry": cell["geometry"], "archived": True}
        places[PLACE_KEYS[point["name"]]] = point
        saved.append(
            {
                "point": {**point, "grid": location["unique_monthly_cell"]},
                "landscape": landscape_for_point(location, profiles),
                "monthly": monthly,
            }
        )
    if not saved:
        raise ValueError("No dated examples available for the selected presentation date")
    return {
        "snapshotDate": now.astimezone(ZoneInfo("Europe/Istanbul")).date().isoformat(),
        "grid": {
            key: [geom.__geo_interface__, profiles[key]]
            for key, geom in zip(planner.locations.ids, planner.locations.geometries, strict=True)
        },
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
        ASSETS[asset].read_text(encoding="utf-8")
        for asset in ("/summer-week.js", "/insights.js", "/map.js", "/app.js")
    )
    data = json.dumps(presentation, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    data = data.replace("<", "\\u003c")
    tags = {
        '<link rel="preload" href="/atlas.webp" as="image">': "",
        '<link rel="stylesheet" href="/vendor/leaflet.css">': f"<style>{leaflet_css}</style>",
        '<link rel="stylesheet" href="/style.css">': f"<style>{atlas_css}</style>",
        '<script src="/vendor/leaflet.js" defer></script>': f"<script>{leaflet}</script>",
        '<script src="/vendor/qrcode.js" defer></script>': "<script>"
        + ASSETS["/vendor/qrcode.js"].read_text(encoding="utf-8")
        + "</script>",
        '<script src="/insights.js" defer></script>': "",
        '<script src="/summer-week.js" defer></script>': "",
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
    parser.add_argument("--pages", action="store_true", help="Write static calendar metadata")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "outputs/presentation/Orman-Atlasi-Sunum.html",
    )
    args = parser.parse_args()
    data = snapshot(datetime.now(UTC))
    html = standalone_html(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    if args.pages:
        week = ASSETS["/summer-week.js"].read_text(encoding="utf-8")
        days = json.loads(week.split(" = ", 1)[1].removesuffix(";\n"))["days"]
        args.output.with_name("atlas-v2.json").write_text(
            json.dumps({"first": days[0], "last": days[-1]}),
            encoding="utf-8",
        )
    print(args.output)


if __name__ == "__main__":
    main()
