"""One 25-step archived forecast; correct precipitation interval endpoints."""

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import requests

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.forecast_inputs import stage_single_run

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
PROBE = BASE / "prospective_sources_probe_v1/20261208T151721Z_0a6c3579"


def main():
    first = json.loads((PROBE / "readback.json").read_bytes())
    assert first["request_count"] == 2
    raw = json.loads((PROBE / "single_run_2024.json").read_bytes())
    # Use the exact original research-cell request position, not its adjusted response point.
    from shapely.geometry import shape

    geometry = ROOT / "data/interim/grid_aoi_parts.geojson"
    assert digest(geometry) == first["geometry_sha256"]
    cell = next(
        f
        for f in json.loads(geometry.read_bytes())["features"]
        if f["properties"]["grid_id"] == first["sample_grid"]
    )
    point = shape(cell["geometry"]).representative_point()
    params = dict(
        latitude=round(point.y, 5),
        longitude=round(point.x, 5),
        run="2024-07-01T00:00",
        models="ecmwf_ifs",
        forecast_hours=25,
        hourly=",".join(k for k in raw["hourly"] if k != "time"),
        wind_speed_unit="ms",
        timezone="GMT",
    )
    start = time.monotonic()
    with requests.get(
        "https://single-runs-api.open-meteo.com/v1/forecast",
        params=params,
        stream=True,
        allow_redirects=False,
        timeout=25,
    ) as response:
        if response.status_code != 200 or "json" not in response.headers.get("Content-Type", ""):
            raise RuntimeError("Forecast access failed; no retry")
        body = bytearray()
        for chunk in response.iter_content(16384):
            if len(body) + len(chunk) > 32768 or time.monotonic() - start > 45:
                raise RuntimeError("Forecast sample bound")
            body.extend(chunk)
    payload = json.loads(body)
    staged = stage_single_run(payload, initialization_utc="2024-07-01T00:00:00+00:00")
    out = (
        BASE
        / "forecast_staging_sample_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    (out / "response.json").write_bytes(body)
    (out / "staged.json").write_text(json.dumps(staged, indent=2) + "\n", encoding="utf-8")
    result = dict(
        status=staged["status"],
        date="2026-12-08",
        request_count=1,
        cumulative_source_probe_requests=first["request_count"] + 2,
        prior_successful_request_before_unit_text_parser_error=1,
        intermediate_response_bytes_not_retained=True,
        complete_cumulative_byte_ledger=False,
        body_bytes=len(body),
        elapsed_seconds=time.monotonic() - start,
        sample_grid=first["sample_grid"],
        rows=len(staged["forecast_rows"]),
        rain_window=staged["window"],
        available_at_utc=None,
        operational_admission=False,
        old_model_input_replacement=False,
        new_label_training_or_prediction=False,
        producer_sha256=digest(Path(__file__)),
        module_sha256=digest(ROOT / "src/wildfire_risk_prediction/forecast_inputs.py"),
        source_probe_receipt_sha256=digest(PROBE / "readback.json"),
        artifacts={p.name: digest(p) for p in out.iterdir() if p.is_file()},
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
