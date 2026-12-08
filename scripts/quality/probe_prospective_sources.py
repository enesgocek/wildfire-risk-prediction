"""Small public metadata/forecast probe; no fitting, event labels or closed-year rows."""

import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import requests
from shapely.geometry import shape

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"


def main():
    start = time.monotonic()
    out = (
        BASE
        / "prospective_sources_probe_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    f = next(
        f
        for f in json.loads(geometry.read_bytes())["features"]
        if f["properties"]["grid_id"] == "E6933_5K_V1_C550_R879"
    )
    point = shape(f["geometry"]).representative_point()
    rows = []
    consumed = 0

    def fetch(role, url, params=None):
        nonlocal consumed
        if len(rows) >= 5 or time.monotonic() - start > 120:
            raise RuntimeError("Probe budget")
        record = dict(role=role, request=len(rows) + 1)
        rows.append(record)
        with requests.get(url, params=params, timeout=25, stream=True, allow_redirects=False) as r:
            record["status"] = r.status_code
            record["content_type"] = r.headers.get("Content-Type", "").split(";")[0]
            body = bytearray()
            for chunk in r.iter_content(16384):
                consumed += len(chunk)
                if (
                    consumed > 2097152
                    or len(body) + len(chunk) > 1048576
                    or time.monotonic() - start > 120
                ):
                    raise RuntimeError("Probe response limit")
                body.extend(chunk)
            record["bytes"] = len(body)
            record["sha256"] = hashlib.sha256(body).hexdigest()
            if "json" in record["content_type"]:
                value = json.loads(body)
                (out / (role + ".json")).write_bytes(body)
            else:
                value = None
            if r.status_code == 429 or r.status_code in (401, 403):
                raise RuntimeError("Access or rate limit; no retry")
            return value

    stop = None
    forecast = None
    try:
        params = dict(
            latitude=round(point.y, 5),
            longitude=round(point.x, 5),
            run="2024-07-01T00:00",
            models="ecmwf_ifs",
            forecast_hours=24,
            hourly="temperature_2m,dew_point_2m,wind_speed_10m,precipitation,soil_moisture_0_to_7cm",
            wind_speed_unit="ms",
            timezone="GMT",
        )
        forecast = fetch(
            "single_run_2024", "https://single-runs-api.open-meteo.com/v1/forecast", params
        )
        archive = fetch("ignition_code_archive_metadata", "https://zenodo.org/api/records/21400143")
        if archive:
            record = dict(
                title=archive.get("metadata", {}).get("title"),
                files=[dict(name=f["key"], bytes=f["size"]) for f in archive.get("files", [])],
            )
            (out / "archive_inventory.json").write_text(
                json.dumps(record, indent=2) + "\n", encoding="utf-8"
            )
    except Exception as exc:
        stop = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
    result = dict(
        status="probe_complete" if stop is None else "probe_stopped_partial_retained",
        stop_code=stop,
        date="2026-12-08",
        request_count=len(rows),
        body_bytes=consumed,
        elapsed_seconds=time.monotonic() - start,
        ledger=rows,
        geometry_sha256=digest(geometry),
        sample_grid="E6933_5K_V1_C550_R879",
        request_is_existing_research_cell_not_personal_location=True,
        requested_run_utc="2024-07-01T00:00:00+00:00",
        requested_model="ecmwf_ifs",
        publication_time_verified=False,
        all_15_model_inputs_compatible=False,
        scientific_years_requested=[2024],
        event_records_or_2025_values_loaded=False,
        new_label_training_or_model_prediction=False,
        producer_sha256=digest(Path(__file__)),
    )
    if forecast and "hourly" in forecast:
        hourly = forecast["hourly"]
        result["forecast_response"] = dict(
            time_count=len(hourly.get("time", [])),
            first=hourly.get("time", [None])[0],
            last=hourly.get("time", [None])[-1],
            units=forecast.get("hourly_units"),
            non_null={k: sum(v is not None for v in a) for k, a in hourly.items() if k != "time"},
            response_metadata_keys=[k for k in forecast if k not in ("hourly", "daily")],
        )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
