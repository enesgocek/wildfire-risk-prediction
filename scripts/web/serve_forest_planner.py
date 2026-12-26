"""Serve the Orman Atlası preview on loopback, using the project's planner logic."""

import argparse
import json
import mimetypes
import webbrowser
from contextlib import closing
from datetime import UTC, date, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pyarrow.parquet as pq

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.web.atlas_bundle import load_bundle
from wildfire_risk_prediction.atlas_fire_weather import AtlasFireWeather
from wildfire_risk_prediction.atlas_landscape import (
    PROFILE_COLUMNS,
    landscape_for_point,
    landscape_profiles,
)
from wildfire_risk_prediction.atlas_monthly_cells import monthly_view
from wildfire_risk_prediction.atlas_noaa_fwi import CACHE_PATH, AtlasNoaaFwi
from wildfire_risk_prediction.atlas_weather import AtlasWeather
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.fire_weather_service import parse_indices
from wildfire_risk_prediction.forest_planner import DayEvidence, ForestPlanner, LocationIndex

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web/forest-planner"
MODULES = ROOT / "node_modules"
ASSETS = {
    "/": WEB / "index.html",
    "/style.css": WEB / "style.css",
    "/app.js": WEB / "app.js",
    "/insights.js": WEB / "insights.js",
    "/vendor/qrcode.js": MODULES / "qrcode-generator/dist/qrcode.js",
    "/map.js": WEB / "map.js",
    "/atlas.webp": WEB / "atlas.webp",
    "/atlas-roads.json": WEB / "atlas-roads.json",
    "/atlas-provinces.json": WEB / "atlas-provinces.json",
    "/places.json": WEB / "places.json",
    "/summer-week.js": WEB / "summer-week.js",
    "/vendor/leaflet.js": MODULES / "leaflet/dist/leaflet.js",
    "/vendor/leaflet.css": MODULES / "leaflet/dist/leaflet.css",
    "/vendor/manrope.woff2": MODULES
    / "@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2",
    "/vendor/manrope-ext.woff2": MODULES
    / "@fontsource-variable/manrope/files/manrope-latin-ext-wght-normal.woff2",
}


def load(path, expected=None):
    if expected is not None and digest(path) != expected:
        raise ValueError(f"Preview source identity mismatch: {path.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_week_point_evidence():
    receipt = load(ROOT / "configs/atlas_effis_week_receipt_v1.json")
    report_path = ROOT / receipt["report"]
    report = load(report_path, receipt["report_sha256"])
    if report["source_run_verified"] is not False or report["production_admission"] is not False:
        raise ValueError("Unexpected evidence admission")
    evidence = []
    for record in report["records"]:
        if record["state"] != "numeric_point_unverified_run":
            continue
        province, day = record["province"], record["requested_catalog_day"]
        raw = report_path.parent / f"{province}_{day}.html"
        if digest(raw) != record["point_response_sha256"]:
            raise ValueError("Week point evidence digest mismatch")
        indices = parse_indices(raw.read_text(encoding="utf-8"))
        if indices != record["indices"]:
            raise ValueError("Week point evidence changed")
        longitude, latitude = receipt["points_longitude_latitude"][province]
        evidence.append(
            DayEvidence(
                longitude,
                latitude,
                day,
                indices["fwi"],
                record["retrieved_at_utc"],
                record["point_response_sha256"],
            )
        )
    return evidence


def build_planner(*, recorded_evidence=True):
    current = load(ROOT / "configs/forest_planner_readiness_v1.json")
    audit = load(ROOT / current["offline_audit"]["path"], current["offline_audit"]["sha256"])
    cells_path = "data/interim/grid_aoi_parts.geojson"
    features = load(ROOT / cells_path, audit["input_hashes"][cells_path])["features"]
    static_name = next(
        name for name in audit["input_hashes"] if name.endswith("static_context.parquet")
    )
    if digest(ROOT / static_name) != audit["input_hashes"][static_name]:
        raise ValueError("Preview retained grid identity mismatch")
    rows = pq.read_table(ROOT / static_name, columns=list(PROFILE_COLUMNS)).to_pylist()
    profiles = landscape_profiles(rows)
    location_index = LocationIndex(features, profiles)
    if not recorded_evidence:
        # The live preview must never fall back to the archived point samples.
        return ForestPlanner(location_index, []), profiles

    access = load(ROOT / "configs/fire_weather_service_access_v1.json")
    report_path = ROOT / access["calendar_probe"]
    report = load(report_path, access["calendar_probe_sha256"])
    evidence = []
    for record in report["records"]:
        raw = report_path.parent / record["response_file"]
        if digest(raw) != record["response_sha256"]:
            raise ValueError("Preview calendar response identity mismatch")
        try:
            parsed = parse_indices(raw.read_text(encoding="utf-8"))
        except ValueError:
            parsed = None
        if parsed != record["indices"]:
            raise ValueError("Preview calendar response has changed meaning")
        evidence.append(
            DayEvidence(
                record["longitude"],
                record["latitude"],
                record["valid_day"],
                parsed["fwi"] if parsed else None,
                record["retrieved_at_utc"],
                record["response_sha256"],
            )
        )
    try:
        more_recent = load_week_point_evidence()
    except (OSError, ValueError, TypeError, KeyError):
        more_recent = []
        print("The recent EFFIS point audit could not be verified.", flush=True)
    new_keys = {(row.longitude, row.latitude, row.provider_day) for row in more_recent}
    evidence = [
        row for row in evidence if (row.longitude, row.latitude, row.provider_day) not in new_keys
    ] + more_recent
    return ForestPlanner(location_index, evidence), profiles


def handler_for(planner, weather, profiles, monthly_cells, fire_weather, noaa_fwi=None):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, payload, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https://tile.openstreetmap.org; "
                "connect-src 'self' https://enesgocek.github.io/wildfire-risk-prediction/; "
                "object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
            )
            self.end_headers()
            try:
                self.wfile.write(payload)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                # A different selection may have cancelled this browser request.
                pass

        def do_GET(self):
            url = urlsplit(self.path)
            if url.path == "/grid.json":
                grid = {
                    key: geom.__geo_interface__
                    for key, geom in zip(
                        planner.locations.ids, planner.locations.geometries, strict=True
                    )
                    if profiles[key].get("seasons")
                }
                self.reply(HTTPStatus.OK, json.dumps(grid).encode(), "application/json")
                return
            if url.path in ASSETS:
                file = ASSETS[url.path]
                mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
                mime = {
                    ".js": "text/javascript",
                    ".webp": "image/webp",
                    ".woff2": "font/woff2",
                }.get(file.suffix, mime)
                self.reply(HTTPStatus.OK, file.read_bytes(), mime)
                return
            if url.path not in (
                "/api/plan",
                "/api/context",
                "/api/archive-context",
                "/api/weather",
                "/api/fire-weather",
            ):
                self.reply(HTTPStatus.NOT_FOUND, b"Not found", "text/plain; charset=utf-8")
                return
            if self.headers.get("Sec-Fetch-Site") == "cross-site":
                self.reply(HTTPStatus.FORBIDDEN, b"Local only", "text/plain")
                return
            try:
                values = parse_qs(url.query, strict_parsing=True, max_num_fields=4)
                if set(values) != {"latitude", "longitude", "start", "days"}:
                    raise ValueError("unexpected query")
                if any(len(items) != 1 for items in values.values()):
                    raise ValueError("repeated query")
                longitude = float(values["longitude"][0])
                latitude = float(values["latitude"][0])
                start, count = values["start"][0], int(values["days"][0])
                now = datetime.now(UTC)
                if url.path == "/api/fire-weather":
                    data = fire_weather.plan(planner.locations, longitude, latitude, start, count)
                elif url.path == "/api/archive-context":
                    location = planner.locations.resolve(longitude, latitude)
                    points, monthly = monthly_view(location, monthly_cells, now, archived=True)
                    data = {
                        "coverage": location["state"],
                        "landscape": landscape_for_point(location, profiles),
                        "monthly_points": points,
                        "monthly_context": monthly,
                    }
                else:
                    data = planner.plan(longitude, latitude, start, count, now_utc=now.isoformat())
                    if url.path in ("/api/weather", "/api/plan"):
                        data["weather"] = weather.for_days(
                            longitude, latitude, [day["requested_day"] for day in data["days"]], now
                        )
                    if url.path in ("/api/context", "/api/plan"):
                        location = planner.locations.resolve(longitude, latitude)
                        data["landscape"] = landscape_for_point(location, profiles)
                        data["monthly_points"], monthly = monthly_view(location, monthly_cells, now)
                        if monthly:
                            data["monthly_context"] = monthly
                        if noaa_fwi:
                            days = [
                                date.fromisoformat(row["requested_day"]) for row in data["days"]
                            ]
                            data["regional_fwi"] = noaa_fwi.for_days(longitude, latitude, days, now)
                code = HTTPStatus.OK
            except (ValueError, OverflowError):
                data = {"message": "Geçerli bir konum, tarih ve gün sayısı belirt."}
                code = HTTPStatus.BAD_REQUEST
            payload = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
            self.reply(code, payload, "application/json; charset=utf-8")

        def log_message(self, *_):
            # Keep selected coordinates out of the local console log.
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open-browser", action="store_true", help="Open the preview when started")
    args = parser.parse_args()
    missing = [name for name, asset in ASSETS.items() if not asset.is_file()]
    if missing:
        parser.error(f"Eksik dosyalar: {missing}. Kurulum için web/forest-planner/README.md")
    planner, profiles, monthly_cells = load_bundle()
    with (
        closing(AtlasFireWeather()) as fire_weather,
        ThreadingHTTPServer(
            ("127.0.0.1", args.port),
            handler_for(
                planner,
                AtlasWeather(),
                profiles,
                monthly_cells,
                fire_weather,
                AtlasNoaaFwi(ROOT / CACHE_PATH, datetime.now(UTC)),
            ),
        ) as server,
    ):
        address = f"http://127.0.0.1:{server.server_port}/"
        print(f"Local: {address}", flush=True)
        if args.open_browser:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
