"""Aggregate co-occurrence only. FIRMS non-detection is not an absence label."""

import argparse
import json
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer

from scripts.quality.run_fwi_reference_comparison import NETCDF
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.feature_join import require
from wildfire_risk_prediction.fwi_reference import nearest_node

FIRMS = ROOT / "data/interim/firms_combined_candidates_2018_2024.csv"
FIRMS_HASH = "37ebb8e1f204b28faf2da21661ff6b0f8e9125c25876b7966df3ae9aea7551c5"
FWI_HASH = "e6b57e8ecbd5836f141eb6d0cbd17dc283d6569bb194c5496861d4ba8e5f5a8e"
KEY = ["grid_id", "day"]
NDMI = "vegetation_30d_ndmi"


def frames():
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    base = ROOT / release["dataset_path"]
    manifest = load(base / "manifest.json", release["dataset_manifest_sha256"])
    groups = []
    for role in ("learning", "tuning", "separate_assessment"):
        path = base / (role + ".parquet")
        require(digest(path) == manifest["artifacts"][path.name]["sha256"], "changed_role")
        groups.append(
            pd.read_parquet(
                path,
                columns=[
                    "grid_id",
                    "issue_cutoff_utc",
                    NDMI,
                    "forest_fraction",
                    "shrub_fraction",
                    "main_0p8",
                ],
            )
        )
    data = pd.concat(groups, ignore_index=True)
    data["start"] = pd.to_datetime(data.issue_cutoff_utc, utc=True)
    require(
        data.main_0p8.all()
        and data.start.dt.year.between(2018, 2023).all()
        and not data.duplicated(["grid_id", "start"]).any(),
        "invalid_support",
    )
    data["month"] = data.start.dt.month
    data["year"] = data.start.dt.year
    data["wooded"] = data.forest_fraction + data.shrub_fraction >= 0.5
    return data


def daily(data):
    # Reset the regular weekly calendar on the first day of each month.
    parts = []
    for lag in range(7):
        days = data.start + timedelta(days=lag)
        keep = days.dt.month.eq(data.month)
        segment = data.loc[keep, ["grid_id", "year", "wooded", "lower_ndmi"]].copy()
        segment["day"] = days[keep]
        parts.append(segment)
    result = pd.concat(parts, ignore_index=True)
    require(not result.duplicated(KEY).any(), "duplicate_day")
    return result


def signals():
    require(digest(FIRMS) == FIRMS_HASH, "changed_FIRMS")
    raw = pd.read_csv(
        FIRMS,
        usecols=[
            "grid_id",
            "candidate_for_event_grouping",
            "detection_timestamp_utc",
            "detection_id",
        ],
    )
    raw["day"] = pd.to_datetime(raw.detection_timestamp_utc, utc=True).dt.floor("D")
    require(
        raw.detection_id.is_unique and raw.candidate_for_event_grouping.eq(True).all(),
        "unexpected_detections",
    )
    return raw.loc[raw.day.dt.year.between(2018, 2023), KEY].drop_duplicates()


def with_fwi(frame):
    require(digest(NETCDF) == FWI_HASH, "changed_FWI")
    cells = frame.grid_id.unique()
    geo = Transformer.from_crs(6933, 4326, always_xy=True)
    locations = []
    with rasterio.open(NETCDF) as src:
        require(src.count == 30 and src.shape == (21, 49), "FWI_grid")
        xs = [src.xy(0, j)[0] for j in range(src.width)]
        ys = [src.xy(i, 0)[1] for i in range(src.height)]
        for cell in cells:
            col, row = cell.split("_")[-2:]
            lon, lat = geo.transform(int(col[1:]) * 5000 + 2500, int(row[1:]) * 5000 + 2500)
            node = nearest_node(lon, lat, xs, ys)
            locations.append((node["native_row"], node["native_column"]))
        rr, cc = np.asarray(locations).T
        values = []
        for band in range(1, 30):
            day = pd.Timestamp(2022, 6, band, tz="UTC")
            require(
                src.tags(band)["NETCDF_DIM_valid_time"] == str(int(day.timestamp())), "FWI_time"
            )
            grid = src.read(band, masked=True).filled(np.nan)
            values.append(
                pd.DataFrame(
                    {"grid_id": cells, "day": day + timedelta(days=1), "prior_fwi": grid[rr, cc]}
                )
            )
    out = frame.merge(pd.concat(values), on=KEY, how="left", validate="one_to_one")
    return out[np.isfinite(out.prior_fwi) & (out.prior_fwi >= 0)].copy()


def summary(frame, keys):
    out = (
        frame.groupby(keys)
        .agg(
            cell_days=("grid_id", "size"),
            signal_days=("detected", "sum"),
            cells=("grid_id", "nunique"),
        )
        .reset_index()
    )
    out["per_1000"] = 1000 * out.signal_days / out.cell_days
    return out


def run():
    data = frames()
    # Same cell and calendar month, using historical observations only for the reference.
    norm = data[data.year <= 2021].groupby(["grid_id", "month"])[NDMI].agg(["median", "count"])
    panel = data.join(norm, on=["grid_id", "month"])
    panel = panel[panel["count"] >= 3].copy()
    panel["lower_ndmi"] = panel[NDMI] < panel["median"]
    days = daily(panel)
    marks = signals()
    days["detected"] = pd.MultiIndex.from_frame(days[KEY]).isin(pd.MultiIndex.from_frame(marks))
    june = days[days.day.between("2022-06-02", "2022-06-30")]
    common = with_fwi(june)
    common["fwi_ge_21_3"] = common.prior_fwi >= 21.3
    out = (
        ROOT
        / "outputs/reports/experiments/ndmi_detection_context_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT))
    for name, frame, keys in [
        ("annual", days, ["year", "lower_ndmi"]),
        ("later", days[days.year >= 2022], ["wooded", "lower_ndmi"]),
        ("later_by_year", days[days.year >= 2022], ["year", "wooded", "lower_ndmi"]),
        ("june", common, ["lower_ndmi", "fwi_ge_21_3"]),
        ("june_wooded", common[common.wooded], ["lower_ndmi", "fwi_ge_21_3"]),
    ]:
        table = summary(frame, keys)
        table.to_csv(out / f"{name}.csv", index=False)
        print(name, table.to_string(index=False))
    report = {
        "eligible_cutoffs": len(data),
        "with_local_median": len(panel),
        "cell_days": len(days),
        "unique_FIRMS_cell_days": len(marks),
        "matched": int(days.detected.sum()),
        "historical_only": True,
        "reference_years": [2018, 2021],
        "minimum_cell_month_samples": 3,
        "fwi_lag_days": 1,
        "fwi_from_utc": "2022-06-01",
        "fwi_to_utc_inclusive": "2022-06-29",
        "june_before_FWI": len(june),
        "june_with_FWI": len(common),
        "daily_observation_status": "unknown",
        "negative_label_permitted": False,
        "fire_probability": False,
        "FWI_sha256": FWI_HASH,
        "FIRMS_sha256": FIRMS_HASH,
    }
    print(report)
    (out / "results.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", required=True)
    parser.parse_args()
    run()
