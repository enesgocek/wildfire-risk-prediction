"""Bounds and response checks for a diagnostic road batch, not feature admission."""

import getpass
import json
import math
import re
import sys
from datetime import datetime
from urllib.request import HTTPRedirectHandler

from shapely.geometry import box, shape

API = "https://api.heigit.org/ohsome-api/v2"
TIMES = {"2017-12-31T00:00:00Z", "2022-01-01T00:00:00Z"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def prompt_key():
    if not sys.stdin.isatty():
        raise ValueError("Interactive terminal required for hidden entry")
    key = getpass.getpass("HeiGIT API anahtari (gizli; kaydedilmez): ").strip()
    if len(key) < 8 or any(c.isspace() for c in key) or "*" in key:
        raise ValueError("Actual unmasked key required")
    return key


def validate_plan(plan):
    queries = plan["queries"]
    if not 1 <= len(queries) <= 13 or len({q["id"] for q in queries}) != len(queries):
        raise ValueError("Invalid query count or duplicate IDs")
    if plan["new_requests_max"] != len(queries) or plan["total_bytes_max"] != 2_097_152:
        raise ValueError("Unexpected total budget")
    if plan["deadline_seconds"] != 600 or plan["socket_timeout_seconds"] != 30:
        raise ValueError("Unexpected time budget")
    if sum(q["response_bytes_max"] for q in queries) > plan["total_bytes_max"]:
        raise ValueError("Per-response budgets exceed total")
    for query in queries:
        expected_path = {
            "json": "/stats/features/length.json",
            "parquet": "/extraction/features.parquet",
        }.get(query["kind"])
        if expected_path is None or query["endpoint"] != API + expected_path:
            raise ValueError("Unexpected endpoint")
        if not re.fullmatch(r"[a-zA-Z0-9_]+", query["id"]):
            raise ValueError("Unsafe query ID")
        maximum = 32768 if query["kind"] == "json" else 1_500_000
        if not 0 < query["response_bytes_max"] <= maximum:
            raise ValueError("Invalid byte budget")
        body = query["body"]
        if body["time"] not in TIMES or body["clip"] is not True:
            raise ValueError("Unexpected time or clipping")
        if body["filter"] != "highway=* and geometry:line":
            raise ValueError("Unexpected filter")
        aoi = body["aoi"]
        if isinstance(aoi, list):
            if len(aoi) != 4 or not (aoi[0] < aoi[2] and aoi[1] < aoi[3]):
                raise ValueError("Invalid bbox")
            geometry = box(*aoi)
        elif not isinstance(aoi, dict) or aoi.get("type") not in {"Polygon", "MultiPolygon"}:
            raise ValueError("Unsupported AOI")
        else:
            geometry = shape(aoi)
        if geometry.is_empty or not geometry.is_valid or geometry.area > 0.01:
            raise ValueError("AOI exceeds diagnostic cell extent")
        if not box(25, 35, 37, 40).covers(geometry):
            raise ValueError("AOI outside four-province diagnostic bounds")


def validate_payload(payload, query, secret):
    if len(payload) > query["response_bytes_max"]:
        raise ValueError("Response byte budget exceeded")
    if secret.encode() in payload:
        raise ValueError("Credential echo; no persistence permitted")
    if query["kind"] == "parquet":
        if len(payload) < 12 or payload[:4] != b"PAR1" or payload[-4:] != b"PAR1":
            raise ValueError("Not a bounded Parquet file")
        return {"parquet_bytes_received_not_geometric_acceptance": True}
    parsed = json.loads(payload)
    if secret in json.dumps(parsed, ensure_ascii=False):
        raise ValueError("Decoded credential echo; no persistence permitted")
    if not isinstance(parsed, dict) or not str(parsed.get("apiVersion", "")).startswith("2."):
        raise ValueError("Unexpected API version or response")
    result = parsed.get("result")
    if not isinstance(result, dict):
        raise ValueError("Missing result")
    stamps, values = result.get("timestamp"), result.get("value")
    if not isinstance(stamps, list) or not isinstance(values, list):
        raise ValueError("Malformed point columns")
    if len(stamps) != 1 or len(values) != 1:
        raise ValueError("Expected one point")
    if datetime.fromisoformat(stamps[0]) != datetime.fromisoformat(query["body"]["time"]):
        raise ValueError("Timestamp mismatch")
    value = values[0]
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Invalid length value")
    attribution = parsed.get("attribution")
    if not isinstance(attribution, dict) or "OpenStreetMap" not in attribution.get("text", ""):
        raise ValueError("Missing source attribution")
    return {"received_raw_length": value, "unit_and_coverage_admitted": False}
