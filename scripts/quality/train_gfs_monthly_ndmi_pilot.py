"""Train a separate, issue-time GFS NDMI pilot and score the fixed 2022 panel."""

import math
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from affine import Affine
from pyproj import Transformer
from scipy.sparse import csr_matrix
from shapely.geometry import box, shape
from shapely.ops import transform as project
from xgboost import XGBRegressor

from scripts.quality.audit_2022_ndmi_weather_sources import CUTOFFS
from scripts.quality.audit_atlas_ndmi_panel import PANEL, REPORTS
from scripts.quality.prepare_gfs_monthly_ndmi_weather import DAYS, TRAIN_DATES, path_for, require
from scripts.quality.run_landsat_spatial_compatibility import save
from scripts.web.serve_forest_planner import ROOT, load
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.monthly_ndmi_inference import LANDSCAPE, scheduled_endpoint

TARGET = "target_future_30d_ndmi"
SOIL = "gfs_soil_0_10cm_m3m3"
GFS_FIELDS = [
    "gfs_temperature_c",
    "gfs_dewpoint_c",
    "gfs_wind_ms",
    SOIL,
    "gfs_rain_24h_mm",
    "gfs_rain_168h_mm",
]
STATIC_FIELDS = [*LANDSCAPE, "issue_year_sine", "issue_year_cosine", "endpoint_lead_days"]
VARIANTS = {
    "gfs_with_0_10cm": STATIC_FIELDS + GFS_FIELDS,
    "gfs_without_soil_moisture": STATIC_FIELDS + [f for f in GFS_FIELDS if f != SOIL],
    "seasonal_landscape": STATIC_FIELDS,
}
MODEL_SETTINGS = dict(
    objective="reg:squarederror",
    tree_method="hist",
    max_depth=4,
    n_estimators=300,
    learning_rate=0.05,
    subsample=0.85,
    colsample_bytree=0.9,
    min_child_weight=20,
    reg_lambda=10,
    random_state=42,
    n_jobs=4,
)
PUBLICATION_PROOFS = [
    "https://zenodo.org/records/3518036",
    "https://doi.org/10.5067/MEaSUREs/SRTM/SRTMGL1.003",
]
SATELLITE_AUDIT = REPORTS / "atlas_ndmi_availability_v1/20261210T021908Z_7697865f/readback.json"
SATELLITE_HASH = "b22c5b07c9c4ea9f8e99bb93c05c4de3fe64f6992f9ffb3be70bdb58afb43abe"


def read_monthly(split, dates, cols, ids=None):
    release = load(ROOT / "configs/monthly_ndmi_release_v1.json")
    folder = ROOT / release["dataset_path"]
    manifest = load(folder / "manifest.json", release["dataset_manifest_sha256"])
    path = folder / f"{split}.parquet"
    expected = manifest["artifacts"][path.name]["sha256"]
    require(digest(path) == expected, "frozen_monthly_artifact_changed")
    filters = [("issue_cutoff_utc", "in", [date.isoformat() for date in dates])]
    if ids:
        filters.append(("grid_id", "in", list(ids)))
    table = pq.read_table(
        path, columns=["grid_id", "issue_cutoff_utc", *cols], filters=filters
    ).to_pandas()
    require(not table.duplicated(["grid_id", "issue_cutoff_utc"]).any(), "duplicate_monthly_keys")
    return table, expected


def area_matrix(geo, grid_ids, affine, dims):
    crs = Transformer.from_crs(4326, 6933, always_xy=True)
    weights, rows, cols = [], [], []
    native_shapes = {}
    height, width = dims
    require(affine.a > 0 and affine.e < 0 and affine.b == affine.d == 0, "gfs_regional_transform")
    inv = ~affine
    for i, grid in enumerate(grid_ids):
        geometry = geo[grid]
        target = project(crs.transform, geometry)
        west, south, east, north = geometry.bounds
        left, top = inv * (west, north)
        right, bottom = inv * (east, south)
        require(0 <= left < right <= width and 0 <= top < bottom <= height, "gfs_extent_missing")
        for r in range(math.floor(top), math.ceil(bottom)):
            for c in range(math.floor(left), math.ceil(right)):
                key = (r, c)
                if key not in native_shapes:
                    x1, y1 = affine * (c, r)
                    x2, y2 = affine * (c + 1, r + 1)
                    native_shapes[key] = project(crs.transform, box(x1, y2, x2, y1))
                fraction = target.intersection(native_shapes[key]).area / target.area
                if fraction > 0:
                    weights.append(fraction)
                    rows.append(i)
                    cols.append(r * width + c)
    matrix = csr_matrix((weights, (rows, cols)), shape=(len(grid_ids), height * width))
    require(np.allclose(matrix.sum(axis=1).A.ravel(), 1, rtol=0, atol=1e-8), "gfs_area_partition")
    return matrix


def native_values(cutoff, matrix, affine, dims, identities):
    rain = []
    receipt_times = []
    state = {}
    for offset in range(DAYS):
        day = cutoff - timedelta(days=offset)
        receipt, array_path = path_for(day, ".json"), path_for(day, ".npz")
        evidence = load(receipt)
        require(digest(array_path) == evidence["arrays_sha256"], "gfs_cached_pixel_identity")
        require(
            Affine(*evidence["crop_transform"][:6]) == affine
            and tuple(evidence["crop_shape"]) == dims
            and evidence["valid_utc"] == day.isoformat(),
            "gfs_window_geometry_or_time",
        )
        recorded = max(
            datetime.fromisoformat(evidence[key])
            for key in ("data_stored_utc", "inventory_stored_utc")
        )
        require(recorded < day <= cutoff, "gfs_not_available_at_cutoff")
        receipt_times.append(recorded)
        identities[day.date().isoformat()] = digest(receipt)
        with np.load(array_path, allow_pickle=False) as data:
            rain.append(data["rain_mm"])
            if offset == 0:
                require(
                    set(data.files)
                    == {
                        "rain_mm",
                        "land",
                        "temperature_k",
                        "dewpoint_k",
                        "wind_u",
                        "wind_v",
                        "soil_0_10",
                    },
                    "gfs_state_features",
                )
                state = {key: data[key] for key in data.files if key != "rain_mm"}
    variables = [
        state["temperature_k"] - 273.15,
        state["dewpoint_k"] - 273.15,
        np.hypot(state["wind_u"], state["wind_v"]),
        state["soil_0_10"],
        rain[0],
        np.sum(rain, axis=0),
    ]
    field_values = np.stack(variables).reshape(len(GFS_FIELDS), -1)
    soil = field_values[GFS_FIELDS.index(SOIL)]
    valid = (
        np.isfinite(field_values).all(axis=0)
        & (state["land"].ravel() == 1)
        & (soil >= 0)
        & (soil <= 1)
    )
    valid &= (field_values[-2:] >= 0).all(axis=0)
    support = matrix @ valid.astype(float)
    complete = support >= 1 - 1e-8
    area_weighted = matrix @ np.where(valid, field_values, 0).T
    # Normalize numerical area-closure residue only, after requiring full support.
    values = np.full(area_weighted.shape, np.nan)
    values[complete] = area_weighted[complete] / support[complete, None]
    return values, support, max(receipt_times)


def add_fields(frame, dates, geo, receipt_hashes):
    info = load(path_for(dates[0], ".json"))
    affine, dims = Affine(*info["crop_transform"][:6]), tuple(info["crop_shape"])
    ids = sorted(frame["grid_id"].unique())
    matrix = area_matrix(geo, ids, affine, dims)
    parts = []
    by_cutoff = frame.groupby("issue_cutoff_utc", sort=True)
    for date in dates:
        values, support, available = native_values(date, matrix, affine, dims, receipt_hashes)
        part = pd.DataFrame(values, columns=GFS_FIELDS, index=pd.Index(ids, name="grid_id"))
        part["gfs_area_support"] = support
        part["gfs_available_by_utc"] = available.isoformat()
        part = by_cutoff.get_group(date.isoformat()).join(part, on="grid_id", validate="one_to_one")
        phase = math.tau * (date.timetuple().tm_yday - 1) / 365.25
        part["issue_year_sine"], part["issue_year_cosine"] = math.sin(phase), math.cos(phase)
        part["endpoint_lead_days"] = (scheduled_endpoint(date) - date).days
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def persistence():
    audit = load(SATELLITE_AUDIT, SATELLITE_HASH)
    out = {}
    for group in audit["results"].values():
        for label, days in group.items():
            for day, sample in days.items():
                windows = sample.get("windows")
                if windows and min(row["support"] for row in windows.values()) >= 0.8:
                    out[(PANEL[label], day + "T00:00:00+00:00")] = windows["30"]["ndmi"]
    return pd.Series(out, name="asof_persistence", dtype=float).rename_axis(
        ["grid_id", "issue_cutoff_utc"]
    )


def metrics(frame, names):
    result = {}
    for name in names:
        compared = frame.dropna(subset=[name, TARGET])
        if compared.empty:
            continue
        residual = compared[name] - compared[TARGET]
        result[name] = {
            "rows": len(residual),
            "mae": float(np.abs(residual).mean()),
            "rmse": float(np.sqrt(np.square(residual).mean())),
            "bias": float(residual.mean()),
        }
    return result


def main():
    start = datetime.now(UTC)
    out = (
        ROOT
        / "outputs/reports/experiments/gfs_monthly_ndmi_pilot_v1"
        / (start.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    selection = load(ROOT / "configs/monthly_ndmi_assistant_selection_v1.json")
    existing = ROOT / selection["model"]
    require(digest(existing) == selection["model_sha256"], "existing_model_identity")
    geo_file = ROOT / "data/interim/grid_aoi_parts.geojson"
    geo = {
        item["properties"]["grid_id"]: shape(item["geometry"])
        for item in load(geo_file)["features"]
    }
    training, train_hash = read_monthly(
        "learning", TRAIN_DATES, [*LANDSCAPE, "future_cutoff_utc", TARGET]
    )
    require(
        training["future_cutoff_utc"].lt("2022-01-01T00:00:00+00:00").all(),
        "training_target_overlap",
    )
    hashes = {}
    training = add_fields(training, TRAIN_DATES, geo, hashes)
    train_columns = [*VARIANTS["gfs_with_0_10cm"], TARGET]
    train = training.dropna(subset=train_columns)
    require(
        set(train.issue_cutoff_utc) == {date.isoformat() for date in TRAIN_DATES},
        "training_dates_incomplete",
    )
    require(np.isfinite(train[train_columns].to_numpy(dtype=float)).all(), "nonfinite_training")
    print(f"Training on {len(train)} rows across {len(TRAIN_DATES)} dates.", flush=True)
    models = {}
    for name, features in VARIANTS.items():
        model = XGBRegressor(**MODEL_SETTINGS)
        model.fit(train[features], train[TARGET])
        model_path = out / (name + ".ubj")
        model.save_model(model_path)
        models[name] = {"features": features, "sha256": digest(model_path)}
        print("Saved", name, flush=True)
    # Panel targets stay unopened until all variants are fit and pinned.
    candidate, panel_hash = read_monthly("tuning", CUTOFFS, LANDSCAPE, PANEL.values())
    require(len(candidate) == 17, "fixed_panel_size")
    panel = add_fields(candidate, CUTOFFS, geo, hashes)
    require(panel[STATIC_FIELDS].notna().all().all(), "panel_static_inputs_missing")
    common = panel[GFS_FIELDS].notna().all(axis=1)
    for name, spec in models.items():
        model_path = out / (name + ".ubj")
        require(digest(model_path) == spec["sha256"], "gfs_pilot_model_identity")
        model = XGBRegressor(n_jobs=4)
        model.load_model(model_path)
        panel[name] = np.nan
        if common.any():
            panel.loc[common, name] = model.predict(panel.loc[common, spec["features"]])
    truth, target_hash = read_monthly("tuning", CUTOFFS, [TARGET], PANEL.values())
    require(
        panel_hash == target_hash and len(truth) == 17 and truth[TARGET].notna().all(),
        "panel_target_identity",
    )
    panel = panel.merge(truth, on=["grid_id", "issue_cutoff_utc"], validate="one_to_one")
    panel = panel.join(persistence(), on=["grid_id", "issue_cutoff_utc"])
    panel["asof_persistence"] = panel["asof_persistence"].where(common.to_numpy())
    panel["province_sample"] = panel.grid_id.map({grid: label for label, grid in PANEL.items()})
    panel["gfs_status"] = np.where(common, "complete", "incomplete_native_gfs_land_support")
    panel_path = out / "panel_predictions.csv"
    panel[
        [
            "province_sample",
            "grid_id",
            "issue_cutoff_utc",
            "gfs_status",
            "gfs_area_support",
            "gfs_available_by_utc",
            *GFS_FIELDS,
            TARGET,
            *models,
            "asof_persistence",
        ]
    ].to_csv(panel_path, index=False)
    same = panel.dropna(subset=["asof_persistence"])
    require(digest(existing) == selection["model_sha256"], "existing_model_changed")
    save(
        out / "readback.json",
        {
            "checked_at_utc": datetime.now(UTC).isoformat(),
            "existing_era5_land_model_sha256": selection["model_sha256"],
            "archive_learning_sha256": train_hash,
            "archive_panel_sha256": panel_hash,
            "geometries_sha256": digest(geo_file),
            "gfs_source_receipt_sha256": hashes,
            "static_source_publication_proofs": PUBLICATION_PROOFS,
            "model_settings": MODEL_SETTINGS,
            "models": models,
            "learning_candidate_rows": len(training),
            "learned_rows": len(train),
            "learned_cells": int(train.grid_id.nunique()),
            "learned_dates": {
                key: int(count) for key, count in train.groupby("issue_cutoff_utc").size().items()
            },
            "panel_rows": len(panel),
            "panel_gfs_rows": int(common.sum()),
            "panel_metrics_gfs_common_rows": metrics(panel, models),
            "panel_metrics_persistence_common_rows": metrics(same, [*models, "asof_persistence"]),
            "predictions_sha256": digest(panel_path),
            "2022_used_for_model_selection": False,
            "archive_satellite_used_as_model_input": False,
            "production_admission": False,
            "test_dates": [date.isoformat() for date in CUTOFFS],
        },
    )
    print(f"Scored {int(common.sum())}/17 fixed 2022 rows.")


if __name__ == "__main__":
    main()
