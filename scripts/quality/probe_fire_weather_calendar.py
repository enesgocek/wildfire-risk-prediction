"""Small current forecast access check, not model scoring or product admission."""

import json
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import requests

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.fire_weather_service import parse_indices, point_parameters

ROOT = Path(__file__).resolve().parents[2]
ENDPOINT = "https://maps.effis.emergency.copernicus.eu/gwis/wms"


def main():
    client_day = date(2026, 12, 9)
    plan = [
        {
            "sample": "Mugla",
            "longitude": 28.3,
            "latitude": 37.1,
            "valid_day": (client_day + timedelta(days=lead)).isoformat(),
            "negative_control": False,
        }
        for lead in range(1, 10)
    ]
    plan.append(
        {
            "sample": "Mugla",
            "longitude": 28.3,
            "latitude": 37.1,
            "valid_day": "2027-01-15",
            "negative_control": True,
        }
    )
    for name, lon, lat in [
        ("Antalya", 30.6, 37.05),
        ("Izmir", 27.1, 38.35),
        ("Mersin", 34.5, 36.9),
    ]:
        plan.append(
            {
                "sample": name,
                "longitude": lon,
                "latitude": lat,
                "valid_day": "2026-12-10",
                "negative_control": False,
            }
        )
    output = (
        ROOT
        / "outputs/reports/dataset/fire_weather_calendar_probe_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    records = []
    result = {
        "version": "fire_weather_calendar_probe_v1",
        "client_day": client_day.isoformat(),
        "endpoint": ENDPOINT,
        "max_requests": 13,
        "max_bytes_per_response": 65536,
        "max_elapsed_seconds": 65,
        "requests_started": 0,
        "records": records,
        "producer_sha256": digest(Path(__file__)),
        "parser_sha256": digest(ROOT / "src/wildfire_risk_prediction/fire_weather_service.py"),
        "public_viewer_config_source_sha256": digest(
            ROOT
            / "outputs/reports/dataset/fire_weather_viewer_public_inspection_v1"
            / "20261209T142051Z_70cc1eda/config_module.js"
        ),
        "numeric_point_access_probe_only": True,
        "model_execution": False,
        "2025_values_requested": False,
        "forecast_publication_time_verified": False,
        "provider_day_to_Turkey_day_reconciled": False,
        "product_admission": False,
    }
    try:
        for query in plan:
            if time.monotonic() - started > 50:
                raise RuntimeError("time_budget_stop")
            params = point_parameters(query["longitude"], query["latitude"], query["valid_day"])
            result["requests_started"] += 1
            print(query["sample"], query["valid_day"], flush=True)
            body = bytearray()
            with requests.get(
                ENDPOINT, params=params, timeout=(5, 10), stream=True, allow_redirects=False
            ) as response:
                if response.status_code != 200:
                    raise RuntimeError(f"http_{response.status_code}_no_retry")
                headers = {
                    key: response.headers.get(key)
                    for key in ("Content-Type", "Date", "Last-Modified", "Cache-Control", "Age")
                }
                for chunk in response.iter_content(16384):
                    if len(body) + len(chunk) > 65536 or time.monotonic() - started > 65:
                        raise RuntimeError("byte_or_time_budget_stop")
                    body.extend(chunk)
            name = f"{query['sample']}_{query['valid_day']}.html"
            (output / name).write_bytes(body)
            text = body.decode("utf-8")
            if "<form" in text.lower() or "sign in" in text.lower():
                raise RuntimeError("login_response_stop_no_retry")
            row = dict(
                query,
                params=params,
                bytes=len(body),
                response_sha256=digest(output / name),
                response_file=name,
                response_headers=headers,
                retrieved_at_utc=datetime.now(UTC).isoformat(),
            )
            try:
                row.update(status="complete_numeric_indices_received", indices=parse_indices(text))
            except ValueError as exc:
                row.update(status="no_usable_numeric_indices", reason=str(exc), indices=None)
            records.append(row)
            time.sleep(0.25)
        result["status"] = "bounded_access_queries_completed_not_product_acceptance"
    except Exception as exc:
        result["status"] = "stopped_on_first_transfer_or_budget_failure"
        result["stop_reason"] = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
    result["elapsed_seconds"] = time.monotonic() - started
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print(result["status"], "numeric_responses", sum(r["indices"] is not None for r in records))


if __name__ == "__main__":
    main()
