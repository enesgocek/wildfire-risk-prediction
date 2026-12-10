"""Evaluate the frozen GFS NDMI models on 22 additional 2022 cutoffs."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from uuid import uuid4

import geopandas as gpd
import numpy as np
import pandas as pd
import requests
from xgboost import XGBRegressor

from scripts.quality.prepare_gfs_monthly_ndmi_weather import (
    CACHE,
    BoundedTransfers,
    extract_day,
    load_saved,
    needed_days,
    require,
)
from scripts.quality.run_landsat_spatial_compatibility import save
from scripts.quality.train_gfs_monthly_ndmi_pilot import (
    CUTOFFS,
    GFS_FIELDS,
    LANDSCAPE,
    STATIC_FIELDS,
    TARGET,
    VARIANTS,
    add_fields,
    metrics,
    read_monthly,
)
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_inference import scheduled_endpoint
from wildfire_risk_prediction.observation_expansion import province_support

DATES = tuple(
    datetime(2022, month, day, tzinfo=UTC)
    for month in range(1, 12)
    for day in (8, 15 if month == 11 else 22)
)
PILOT = ROOT / "outputs/reports/experiments/gfs_monthly_ndmi_pilot_v1/20261210T023948Z_be1c5a44"
PILOT_HASH = "611c24378d81aeccaf2733b22bfdd719bc18f7ac1209c5a7c0a0336aeff2e4fb"
FULL = "gfs_with_0_10cm"
NO_SOIL = "gfs_without_soil_moisture"
STATIC = "seasonal_landscape"


def fetch_weather(out, days):
    CACHE.mkdir(parents=True, exist_ok=True)
    budget = BoundedTransfers()
    statuses = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        jobs = {pool.submit(extract_day, day, day in DATES, budget): day for day in days}
        for index, job in enumerate(as_completed(jobs), start=1):
            day = jobs[job].date().isoformat()
            try:
                job.result()
                statuses[day] = "complete"
            except (KeyError, TypeError, ValueError, OSError, requests.RequestException) as exc:
                statuses[day] = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            if index % 20 == 0 or statuses[day] != "complete":
                print(f"Weather {index}/{len(days)} {day} {statuses[day]}", flush=True)
    failures = sorted(day for day, status in statuses.items() if status != "complete")
    save(
        out / "weather_transfer.json",
        {
            "requests": budget.requests,
            "new_body_bytes": budget.downloaded,
            "statuses": dict(sorted(statuses.items())),
        },
    )
    require(not failures, "weather_dates_incomplete: " + ", ".join(failures))


def performance(group):
    paired = group.dropna(subset=[*VARIANTS])
    result = metrics(paired, VARIANTS)
    return {
        "candidate_rows": len(group),
        "scored_rows": len(paired),
        "scored_cells": paired.grid_id.nunique(),
        **{
            f"{model}_{stat}": result.get(model, {}).get(stat, np.nan)
            for model in VARIANTS
            for stat in ("mae", "rmse")
        },
        "soil_gain_mae": result.get(NO_SOIL, {}).get("mae", np.nan)
        - result.get(FULL, {}).get("mae", np.nan),
        "gfs_gain_over_static_mae": result.get(STATIC, {}).get("mae", np.nan)
        - result.get(FULL, {}).get("mae", np.nan),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch-weather", action="store_true")
    args = parser.parse_args()
    require(not set(DATES) & set(CUTOFFS), "original_pilot_cutoff_overlap")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    out = ROOT / "outputs/reports/experiments/gfs_monthly_ndmi_expanded_v1" / stamp
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    pilot = load(PILOT / "readback.json", PILOT_HASH)
    selection = load(ROOT / "configs/monthly_ndmi_assistant_selection_v1.json")
    existing = ROOT / selection["model"]
    require(digest(existing) == pilot["existing_era5_land_model_sha256"], "era5_model_changed")
    frozen = {}
    for name, features in VARIANTS.items():
        path, spec = PILOT / f"{name}.ubj", pilot["models"][name]
        require(
            spec["features"] == features and digest(path) == spec["sha256"], "gfs_model_changed"
        )
        model = XGBRegressor(n_jobs=4)
        model.load_model(path)
        require(model.get_booster().feature_names == features, "gfs_model_schema_changed")
        frozen[name] = model

    days = sorted(needed_days(DATES))
    if args.fetch_weather:
        fetch_weather(out, days)
    require(all(load_saved(day, {"rain_mm"}) for day in days), "weather_cache_incomplete")
    parts_path = ROOT / "data/interim/grid_aoi_parts.geojson"
    require(digest(parts_path) == pilot["geometries_sha256"], "gfs_area_geometry_changed")
    parts = gpd.read_file(parts_path)
    geo = dict(zip(parts.grid_id, parts.geometry, strict=True))
    candidate, source_hash = read_monthly("tuning", DATES, LANDSCAPE)
    require(source_hash == pilot["archive_panel_sha256"], "panel_source_changed")
    require(np.isfinite(candidate[LANDSCAPE]).all().all(), "static_input_missing")
    hashes = {}
    panel = add_fields(candidate, DATES, geo, hashes)
    require(set(hashes) == {day.date().isoformat() for day in days}, "gfs_evidence_incomplete")
    common = np.isfinite(panel[GFS_FIELDS]).all(axis=1)
    require(np.isfinite(panel[STATIC_FIELDS]).all().all(), "panel_static_inputs_missing")
    for name, model in frozen.items():
        panel[name] = np.nan
        panel.loc[common, name] = model.predict(panel.loc[common, VARIANTS[name]])
    require(np.isfinite(panel.loc[common, list(VARIANTS)]).all().all(), "nonfinite_gfs_prediction")
    require(panel.loc[common, "issue_cutoff_utc"].nunique() == len(DATES), "unscored_cutoff")

    truth, target_hash = read_monthly("tuning", DATES, [TARGET, "future_cutoff_utc"])
    endpoints = {date.isoformat(): scheduled_endpoint(date).isoformat() for date in DATES}
    require(
        target_hash == source_hash
        and len(truth) == len(panel)
        and truth[TARGET].between(-1, 1).all()
        and truth.future_cutoff_utc.eq(truth.issue_cutoff_utc.map(endpoints)).all(),
        "panel_target_invalid",
    )
    panel = panel.merge(truth, on=["grid_id", "issue_cutoff_utc"], validate="one_to_one")
    require(len(panel) == len(truth), "panel_target_join_incomplete")

    config = load(ROOT / "configs/observation_expansion_v1.json")
    boundaries = ROOT / config["boundary_folder"]
    boundary = load(boundaries / "readback.json", config["boundary_readback_sha256"])
    provinces_path = boundaries / "provinces.geojson"
    require(digest(provinces_path) == boundary["boundary_sha256"], "province_boundaries_changed")
    geography, _ = province_support(parts, gpd.read_file(provinces_path))
    panel["province"] = panel.grid_id.map(geography.set_index("grid_id").primary_province)
    require(panel.province.notna().all(), "province_assignment_missing")
    panel["issue_month"] = panel.issue_cutoff_utc.str[:7]
    panel["status"] = np.where(panel[FULL].notna(), "scored", "incomplete_native_gfs_land_support")

    tables = {}
    for table, keys in {
        "by_date": ["issue_cutoff_utc"],
        "by_month": ["issue_month"],
        "by_province": ["province"],
        "by_date_and_province": ["issue_cutoff_utc", "province"],
        "by_cell": ["grid_id"],
    }.items():
        tables[table] = pd.DataFrame(
            [
                dict(zip(keys, key, strict=True)) | performance(group)
                for key, group in panel.groupby(keys)
            ]
        )
    tables["predictions"] = panel[
        [
            "grid_id",
            "province",
            "issue_cutoff_utc",
            "future_cutoff_utc",
            "status",
            "gfs_area_support",
            "gfs_available_by_utc",
            *GFS_FIELDS,
            TARGET,
            *VARIANTS,
        ]
    ].sort_values(["issue_cutoff_utc", "grid_id"])
    outputs = {}
    for name, table in tables.items():
        path = out / f"{name}.csv"
        table.to_csv(path, index=False)
        outputs[path.name] = digest(path)

    require(digest(existing) == pilot["existing_era5_land_model_sha256"], "era5_model_changed")
    by_date = tables["by_date"]
    save(
        out / "readback.json",
        {
            "model_receipt_sha256": PILOT_HASH,
            "frozen_models_sha256": {key: spec["sha256"] for key, spec in pilot["models"].items()},
            "existing_model_sha256": digest(existing),
            "panel_source_sha256": source_hash,
            "province_boundary_sha256": boundary["boundary_sha256"],
            "geometries_sha256": pilot["geometries_sha256"],
            "gfs_source_receipt_sha256": hashes,
            "cutoffs_utc": list(endpoints),
            "candidate_cells": int(panel.grid_id.nunique()),
            "overall": performance(panel),
            "equal_date_weight_mae": {
                name: float(by_date[f"{name}_mae"].mean()) for name in VARIANTS
            },
            "positive_soil_gain_groups": {
                name: int((tables[name].soil_gain_mae > 0).sum())
                for name in (
                    "by_date",
                    "by_month",
                    "by_province",
                    "by_date_and_province",
                    "by_cell",
                )
            },
            "artifacts_sha256": outputs,
        },
    )
    print(performance(panel), flush=True)


if __name__ == "__main__":
    main()
