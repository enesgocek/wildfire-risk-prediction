"""Check dated 2022 GFS receipts and compare diagnostic IFS weather inputs."""

import json
import math
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from uuid import uuid4

import pandas as pd
import pyarrow.parquet as pq
import requests
from shapely.geometry import shape

from scripts.quality.audit_atlas_ndmi_panel import AUTUMN, PANEL, REFERENCE, REPORTS, SUMMER
from scripts.quality.run_landsat_spatial_compatibility import save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_inference import WEATHER

CUTOFFS = (SUMMER, AUTUMN, REFERENCE)
GFS = "https://noaa-gfs-bdp-pds.s3.amazonaws.com"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
UNITS = {
    "temperature_2m": "°C",
    "dew_point_2m": "°C",
    "wind_speed_10m": "m/s",
    "precipitation": "mm",
    "soil_moisture_0_to_7cm": "m³/m³",
}


def get_small(url, *, limit, params=None, headers=None, status=200):
    with requests.get(
        url, params=params, headers=headers, allow_redirects=False, stream=True, timeout=(6, 20)
    ) as response:
        if response.status_code != status:
            raise ValueError(f"http_{response.status_code}")
        body = bytearray()
        for chunk in response.iter_content(chunk_size=8192):
            if len(body) + len(chunk) > limit:
                raise ValueError("response_exceeds_small_probe_limit")
            body.extend(chunk)
        evidence = {
            key: response.headers.get(key)
            for key in ("Date", "Last-Modified", "ETag", "Content-Range")
        }
    return bytes(body), evidence


def gfs_sample(cutoff, output):
    initialized = cutoff - timedelta(hours=6)
    lead = 5
    url = f"{GFS}/gfs.{initialized:%Y%m%d}/18/atmos/gfs.t18z.pgrb2.0p25.f{lead:03}"
    inventory, inventory_headers = get_small(url + ".idx", limit=64 * 1024)
    grib, headers = get_small(url, limit=16, headers={"Range": "bytes=0-15"}, status=206)
    if not (len(grib) == 16 and grib.startswith(b"GRIB") and grib[7] == 2):
        raise ValueError("expected_grib2_signature")
    stored = parsedate_to_datetime(headers["Last-Modified"])
    stored_index = parsedate_to_datetime(inventory_headers["Last-Modified"])
    lines = inventory.decode("ascii").splitlines()
    if not lines or any(f":d={initialized:%Y%m%d%H}:" not in line for line in lines):
        raise ValueError("gfs_run_identity")
    soil = [line.split(":")[4] for line in lines if ":SOILW:" in line]
    if not soil:
        raise ValueError("gfs_soil_layer_inventory_missing")
    selected = [
        line
        for line in lines
        if any(
            query in line
            for query in (
                ":SOILW:",
                ":APCP:surface:",
                ":DPT:2 m above ground:",
                ":TMP:2 m above ground:",
                ":UGRD:10 m above ground:",
                ":VGRD:10 m above ground:",
            )
        )
    ]
    path = output / f"gfs_{initialized:%Y%m%d%H}.idx"
    path.write_bytes(inventory)
    return {
        "url": url,
        "initialization_utc": initialized.isoformat(),
        "valid_utc": (initialized + timedelta(hours=lead)).isoformat(),
        "archive_object_headers": headers,
        "inventory_headers": inventory_headers,
        "both_archive_timestamps_before_cutoff": max(stored, stored_index) < cutoff,
        "inventory_sha256": digest(path),
        "soil_layers": soil,
        "has_0_to_7cm_layer": "0-0.07 m below ground" in soil,
        "selected_inventory_lines": selected,
    }


def archived_weather():
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    folder = ROOT / release["dataset_path"]
    manifest = load(folder / "manifest.json", release["dataset_manifest_sha256"])
    path = folder / "tuning.parquet"
    expected = manifest["artifacts"][path.name]["sha256"]
    if digest(path) != expected:
        raise ValueError("archived_weather_changed")
    values = (
        pq.read_table(
            path,
            columns=["grid_id", "issue_cutoff_utc", *WEATHER],
            filters=[
                ("grid_id", "in", list(PANEL.values())),
                ("issue_cutoff_utc", "in", [cutoff.isoformat() for cutoff in CUTOFFS]),
            ],
        )
        .to_pandas()
        .set_index(["grid_id", "issue_cutoff_utc"], verify_integrity=True)
    )
    return values, expected


def point_summaries(payload, cutoff):
    if payload["utc_offset_seconds"] != 0 or any(
        payload["hourly_units"].get(field) != unit for field, unit in UNITS.items()
    ):
        raise ValueError("unexpected_ifs_times_or_units")
    hourly = pd.DataFrame(payload["hourly"])
    stamps = pd.to_datetime(hourly.pop("time"), utc=True)
    expected = pd.date_range(cutoff - timedelta(days=14), cutoff, freq="h", inclusive="left")
    if not pd.DatetimeIndex(stamps).equals(expected) or set(hourly.columns) != set(UNITS):
        raise ValueError("incomplete_ifs_time_window")
    if not all(math.isfinite(value) for field in UNITS for value in hourly[field]):
        raise ValueError("missing_ifs_point_values")
    recent = hourly.iloc[-24:]
    values = {
        "temperature_mean_c": recent.temperature_2m.mean(),
        "temperature_min_c": recent.temperature_2m.min(),
        "temperature_max_c": recent.temperature_2m.max(),
        "dewpoint_mean_c": recent.dew_point_2m.mean(),
        "wind_speed_mean_ms": recent.wind_speed_10m.mean(),
        "wind_speed_max_ms": recent.wind_speed_10m.max(),
        "soil_water_layer_1_mean": recent.soil_moisture_0_to_7cm.mean(),
    }
    values.update(
        {
            f"rain_{h}h_nonnegative_mm": hourly.precipitation.iloc[-h:].sum()
            for h in (24, 72, 168, 336)
        }
    )
    return {key: float(values[key]) for key in WEATHER}


def ifs_samples(cutoff, cells, archive, output):
    rows = [
        (label, grid, cells[grid])
        for label, grid in PANEL.items()
        if (grid, cutoff.isoformat()) in archive.index
    ]
    params = {
        "latitude": ",".join(f"{point.y:.7f}" for _, _, point in rows),
        "longitude": ",".join(f"{point.x:.7f}" for _, _, point in rows),
        "start_date": (cutoff - timedelta(days=14)).date().isoformat(),
        "end_date": (cutoff - timedelta(days=1)).date().isoformat(),
        "models": "ecmwf_ifs",
        "hourly": ",".join(UNITS),
        "temperature_unit": "celsius",
        "wind_speed_unit": "ms",
        "precipitation_unit": "mm",
        "timezone": "GMT",
        "elevation": ",".join(["nan"] * len(rows)),
        "cell_selection": "nearest",
    }
    body, headers = get_small(ARCHIVE, params=params, limit=256 * 1024)
    file = output / f"ifs_{cutoff:%Y%m%d}.json"
    file.write_bytes(body)
    reply = json.loads(body)
    if not isinstance(reply, list) or len(reply) != len(rows):
        raise ValueError("ifs_location_count_mismatch")
    result = {}
    for pos, ((label, grid, point), payload) in enumerate(zip(rows, reply, strict=True)):
        if payload.get("location_id", 0) != pos:
            raise ValueError("ifs_location_order_changed")
        lat, lon = payload["latitude"], payload["longitude"]
        if max(abs(lat - point.y), abs(lon - point.x)) > 0.15:
            raise ValueError("unexpected_ifs_grid_location")
        observed = archive.loc[(grid, cutoff.isoformat()), WEATHER]
        values = point_summaries(payload, cutoff)
        result[label] = {
            "grid_id": grid,
            "ifs_latitude_longitude": [lat, lon],
            "ifs_point_summaries": values,
            "archived_era5_land_aois": {key: float(observed[key]) for key in WEATHER},
            "ifs_minus_archive": {
                key: value - float(observed[key]) for key, value in values.items()
            },
            "returned_response_keys": sorted(payload),
            "forecast_initialization_or_issue_time_verified": False,
        }
    return {
        "response_sha256": digest(file),
        "response_headers": headers,
        "request": params,
        "samples": result,
    }


def main():
    out = (
        REPORTS
        / "ndmi_2022_weather_source_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    print(out.relative_to(ROOT), flush=True)
    weather, identity = archived_weather()
    geo = load(ROOT / "data/interim/grid_aoi_parts.geojson")
    cells = {
        f["properties"]["grid_id"]: shape(f["geometry"]).representative_point()
        for f in geo["features"]
        if f["properties"]["grid_id"] in PANEL.values()
    }
    results = {}
    for cutoff in CUTOFFS:
        day = cutoff.date().isoformat()
        sample = {}
        try:
            sample["gfs"] = gfs_sample(cutoff, out)
        except (ValueError, KeyError, TypeError, requests.RequestException) as exc:
            sample["gfs"] = {
                "error": str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            }
        try:
            sample["ifs"] = ifs_samples(cutoff, cells, weather, out)
        except (ValueError, KeyError, TypeError, requests.RequestException) as exc:
            sample["ifs"] = {
                "error": str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            }
        results[day] = sample
    save(
        out / "readback.json",
        {
            "checked_at_utc": datetime.now(UTC).isoformat(),
            "archive_sha256": identity,
            "results": results,
            "eligible_archived_rows": len(weather),
            "model_calls": 0,
            "model_compatible_source_found": False,
            "weather_point_comparisons_are_not_area_weighted_ifs": True,
            "prediction_or_production_admission": False,
        },
    )


if __name__ == "__main__":
    main()
