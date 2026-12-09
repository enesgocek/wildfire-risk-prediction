"""Vector readback of cached vegetation summaries; never assign a research target."""

from datetime import timedelta

import numpy as np
import pandas as pd

VALUES = {
    "ndvi_median_mean": "ndvi_m2",
    "ndmi_median_mean": "ndmi_m2",
    "valid_observation_count_mean": "observation_count_m2",
    "latest_pixel_age_mean_days": "latest_age_days_m2",
    "median_pixel_age_mean_days": "median_age_days_m2",
}


def check_table(frame, cutoff, areas):
    cutoff = pd.Timestamp(cutoff)
    if cutoff.tzinfo is None:
        raise ValueError("UTC-aware cutoff required")
    if len(frame) != 2 * len(areas) or frame.duplicated(["grid_id", "window_days"]).any():
        raise ValueError("Duplicate or incomplete cell/window keys")
    if set(frame.window_days) != {30, 60}:
        raise ValueError("Unexpected summary windows")
    if (
        not frame.available_at.isna().all()
        or not frame.usage.eq("retrospective_candidate_only").all()
    ):
        raise ValueError("Unknown availability or retrospective usage changed")
    if not frame.processing_version.eq("landsat_seasonal_window_v1").all():
        raise ValueError("Mixed processing version")
    if not pd.to_datetime(frame.snapshot_cutoff_utc, utc=True).eq(cutoff).all():
        raise ValueError("Snapshot cutoff differs from manifest")
    result = {}
    for days, part in frame.groupby("window_days"):
        if set(part.grid_id) != set(areas):
            raise ValueError("Cell scope differs from AOI")
        start = cutoff - timedelta(days=int(days))
        if not pd.to_datetime(part.window_start_utc, utc=True).eq(start).all():
            raise ValueError("Summary interval start mismatch")
        latest = pd.to_datetime(part.source_acquisition_latest_utc, utc=True, format="ISO8601")
        if not ((latest.ge(start) & latest.lt(cutoff)) | latest.isna()).all():
            raise ValueError("Source image outside the strict past interval")
        numeric = part[["valid_area_m2", "aoi_area_m2", "support_to_aoi_ratio"]]
        if not np.isfinite(numeric).all().all() or part.valid_area_m2.lt(0).any():
            raise ValueError("Invalid support numbers")
        expected_area = part.grid_id.map(areas)
        np.testing.assert_allclose(part.aoi_area_m2, expected_area, rtol=1e-9, atol=1e-7)
        np.testing.assert_allclose(
            part.support_to_aoi_ratio, part.valid_area_m2 / expected_area, rtol=1e-9, atol=1e-8
        )
        supported = part.valid_area_m2.gt(0)
        values = part.loc[supported, list(VALUES)]
        if (
            not np.isfinite(values).all().all()
            or part.loc[~supported, list(VALUES)].notna().any().any()
        ):
            raise ValueError("Value/support missingness mismatch")
        if (
            values[["ndvi_median_mean", "ndmi_median_mean"]].abs().gt(1 + 1e-7).any().any()
            or values.valid_observation_count_mean.lt(1 - 1e-7).any()
            or values.latest_pixel_age_mean_days.lt(0).any()
            or values.latest_pixel_age_mean_days.gt(values.median_pixel_age_mean_days).any()
            or values.median_pixel_age_mean_days.gt(days + 1e-7).any()
        ):
            raise ValueError("Existing index/age/count bounds failed")
        if latest.loc[supported].isna().any():
            raise ValueError("Supported values lack source acquisition time")
        result[int(days)] = part.set_index("grid_id")
    return result


def check_raw_shard(raw, spec, tables, areas, basename):
    if raw["contract"] != spec or raw["available_at"] is not None:
        raise ValueError("Raw contract or unknown availability changed")
    days = raw["window_days"]
    if days not in (30, 60):
        raise ValueError("Unknown raw window")
    ids = raw["grid_ids"]
    props = raw["properties"]
    if (
        len(ids) != len(set(ids))
        or len(ids) != len(props)
        or set(ids) != {r["grid_id"] for r in props}
        or not set(ids) <= set(areas)
    ):
        raise ValueError("Raw shard cell identities differ")
    cutoff = pd.Timestamp(spec["target"], tz="UTC")
    times = pd.to_datetime(raw["scene_acquisition_utc"], utc=True, format="ISO8601")
    if (
        len(times) != len(raw["scene_ids"])
        or len(set(raw["scene_ids"])) != len(times)
        or not (times >= cutoff - timedelta(days=days)).all()
        or not (times < cutoff).all()
    ):
        raise ValueError("Raw scene identities or acquisition interval differ")
    saved = tables[days].reindex(ids)
    properties = pd.DataFrame(props).set_index("grid_id").reindex(ids)
    support = properties.reindex(columns=["vegetation_support_m2"]).fillna(0).iloc[:, 0]
    if not np.isfinite(support).all() or support.lt(0).any():
        raise ValueError("Invalid raw support")
    integrals = properties.reindex(columns=list(VALUES.values())).astype(float)
    zero = support.eq(0)
    if (integrals.loc[zero].notna() & integrals.loc[zero].ne(0)).any().any():
        raise ValueError("Raw integral without support")
    expected = np.full(integrals.shape, np.nan)
    np.divide(
        integrals.to_numpy(),
        support.to_numpy()[:, None],
        out=expected,
        where=support.to_numpy()[:, None] > 0,
    )
    np.testing.assert_allclose(saved[list(VALUES)], expected, rtol=1e-9, atol=1e-8, equal_nan=True)
    np.testing.assert_allclose(saved.valid_area_m2, support, rtol=1e-9, atol=1e-8)
    if not saved.source_batch.eq(basename).all():
        raise ValueError("Raw shard provenance differs")
    latest = pd.to_datetime(saved.source_acquisition_latest_utc, utc=True, format="ISO8601")
    if not (latest.eq(times.max()).all() if len(times) else latest.isna().all()):
        raise ValueError("Latest batch acquisition differs")
    return {(grid, days) for grid in ids}
