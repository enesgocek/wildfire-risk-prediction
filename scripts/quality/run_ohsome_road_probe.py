"""One user-run historical-road probe; API key is prompted, never persisted."""

import argparse
import getpass
import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

import geopandas as gpd

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
GEOMETRY = ROOT / "data/interim/grid_aoi_parts.geojson"
GEOMETRY_SHA = "f589f6027d28ce1911d080763e195062dcaaf4e9567fb4072d14c454bf28a2f9"
ENDPOINT = "https://api.heigit.org/ohsome-api/v2/stats/features/length.json"
TIME = "2017-12-31T00:00:00Z"
GRID = "E6933_5K_V1_C550_R879"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Authorization must not be forwarded to any redirect target.
        return None


def prompt_key():
    if not sys.stdin.isatty():
        raise ValueError("A real interactive terminal is required for hidden key entry")
    key = getpass.getpass("HeiGIT API anahtari (gizli; kaydedilmez): ").strip()
    if len(key) < 8 or any(c.isspace() for c in key) or "*" in key:
        raise ValueError("Use the actual copied key, not its masked display")
    return key


def validate_response(payload: bytes, secret: str):
    if secret.encode() in payload:
        raise ValueError("Response includes credential; it will not be written")
    item = json.loads(payload)
    if (
        not isinstance(item, dict)
        or "error" in item
        or not str(item.get("apiVersion", "")).startswith("2.")
    ):
        raise ValueError("Unexpected API response")
    result = item.get("result", {})
    stamps, values = result.get("timestamp", []), result.get("value", [])
    if len(stamps) != 1 or len(values) != 1:
        raise ValueError("Expected one historical point")
    if datetime.fromisoformat(stamps[0]) != datetime.fromisoformat(TIME):
        raise ValueError("Wrong historical timestamp")
    value = values[0]
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Invalid nonnegative length")
    return value


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan-only", action="store_true")
    mode.add_argument("--prompt-key", action="store_true")
    args = parser.parse_args()
    if digest(GEOMETRY) != GEOMETRY_SHA:
        raise ValueError("Geometry changed")
    parts = gpd.read_file(GEOMETRY).to_crs(4326)
    aoi = parts.loc[parts.grid_id.eq(GRID)]
    if len(aoi) != 1:
        raise ValueError("Expected exactly one existing grid cell")
    body = {
        "aoi": aoi.geometry.iloc[0].__geo_interface__,
        "filter": "highway=* and geometry:line",
        "time": TIME,
        "clip": True,
    }
    plan = {
        "endpoint": ENDPOINT,
        "body": body,
        "grid_id": GRID,
        "geometry_sha256": GEOMETRY_SHA,
        "producer_sha256": digest(Path(__file__)),
        "requests_max": 1,
        "response_bytes_max": 524288,
        "socket_timeout_seconds": 20,
        "automatic_retry": False,
        "follow_redirects": False,
        "key_stored_or_printed": False,
        "2025_values_accessed": False,
        "units_and_feature_admission": "must_be_verified_after_response",
        "mapped_highway_includes_paths_not_traffic_or_construction_date": True,
    }
    if args.plan_only:
        print(json.dumps({"status": "offline_plan_only_no_network_no_key", **plan}))
        return
    key = prompt_key()
    request = Request(
        ENDPOINT,
        data=json.dumps(body).encode(),
        method="POST",
        headers={"Authorization": key, "Content-Type": "application/json"},
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            raw = response.read(524289)
            if response.status != 200 or len(raw) > 524288:
                raise ValueError("Response unsuccessful or over byte budget")
        value = validate_response(raw, key)
    except HTTPError as error:
        print(
            f"HTTP {error.code}; duruldu, tekrar istek yok. Anahtari veya hata govdesini paylasma."
        )
        return
    except (URLError, TimeoutError, ValueError):
        print("Baglanti/yanit denetimi tamamlanamadi; duruldu. Anahtari paylasma.")
        return
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_road_probe_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    (output / "response.json").write_bytes(raw)
    receipt = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "plan": plan,
        "response_sha256": digest(output / "response.json"),
        "response_bytes": len(raw),
        "one_point_value_received": value,
        "historical_map_coverage_or_unit_accepted": False,
        "label_or_final_merge_or_training": False,
    }
    (output / "readback.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Tek tarihli yanit kaydedildi; veri/etiket kabulu degildir.")
    print("Sonuc klasoru:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
