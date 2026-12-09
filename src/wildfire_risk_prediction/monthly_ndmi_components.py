"""Separate historical vegetation inputs and future observed-index candidates."""

from datetime import timedelta

import numpy as np
import pandas as pd

FIELDS = {
    "ndvi": "ndvi_median_mean",
    "ndmi": "ndmi_median_mean",
    "support_to_aoi_ratio": "support_to_aoi_ratio",
    "valid_observation_count": "valid_observation_count_mean",
    "latest_pixel_age_days": "latest_pixel_age_mean_days",
    "median_pixel_age_days": "median_pixel_age_mean_days",
}


def pair_tables(current, future, grid_ids, issue, endpoint):
    """Return two unjoined components, retaining missing values and raw QA ratios."""
    issue, endpoint = pd.Timestamp(issue), pd.Timestamp(endpoint)
    if issue.tzinfo is None or endpoint.tzinfo is None:
        raise ValueError("Explicit UTC times required")
    if issue.utcoffset().total_seconds() or endpoint.utcoffset().total_seconds():
        raise ValueError("UTC offsets required")
    lead = (endpoint - issue).total_seconds() / 86400
    if lead not in {30, 31, 32, 35, 36} or issue.year not in range(2018, 2024):
        raise ValueError("Unsupported nonoverlapping monthly endpoint")
    if endpoint.year not in range(2018, 2024):
        raise ValueError("Validation and final sources are closed in this preparation")
    ids = sorted(grid_ids)
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate cohort cell")
    for frame, cutoff in [(current, issue), (future, endpoint)]:
        if frame.duplicated(["grid_id", "window_days"]).any():
            raise ValueError("Duplicate source key")
        if not pd.to_datetime(frame.snapshot_cutoff_utc, utc=True).eq(cutoff).all():
            raise ValueError("Source cutoff mismatch")
        if not set(ids) <= set(frame.grid_id):
            raise ValueError("Incomplete cell cohort")
    a = current.loc[current.window_days.eq(30)].set_index("grid_id").reindex(ids)
    b = current.loc[current.window_days.eq(60)].set_index("grid_id").reindex(ids)
    c = future.loc[future.window_days.eq(30)].set_index("grid_id").reindex(ids)
    if any(part.snapshot_cutoff_utc.isna().any() for part in (a, b, c)):
        raise ValueError("Missing source window")
    keys = {"grid_id": ids, "issue_cutoff_utc": issue.isoformat()}
    inputs = pd.DataFrame({**keys, "known_endpoint_lead_days": int(lead)})
    for days, part in [(30, a), (60, b)]:
        if (
            not pd.to_datetime(part.window_start_utc, utc=True)
            .eq(issue - timedelta(days=days))
            .all()
        ):
            raise ValueError("Input window differs")
        latest = pd.to_datetime(part.source_acquisition_latest_utc, utc=True, format="ISO8601")
        if not ((latest.lt(issue) & latest.ge(issue - timedelta(days=days))) | latest.isna()).all():
            raise ValueError("Future image in the input component")
        for name, source in FIELDS.items():
            inputs[f"vegetation_{days}d_{name}"] = part[source].to_numpy(dtype=float)
        inputs[f"vegetation_{days}d_batch_latest_acquisition_utc"] = (
            part.source_acquisition_latest_utc.fillna("").to_numpy()
        )
    inputs["input_missing_any_index"] = (
        inputs[[f"vegetation_{d}d_{field}" for d in (30, 60) for field in ("ndvi", "ndmi")]]
        .isna()
        .any(axis=1)
    )
    inputs["input_support_ratio_above_one_any"] = inputs.vegetation_30d_support_to_aoi_ratio.gt(
        1 + 1e-7
    ) | inputs.vegetation_60d_support_to_aoi_ratio.gt(1 + 1e-7)
    targets = pd.DataFrame(
        {
            **keys,
            "future_cutoff_utc": endpoint.isoformat(),
            "future_window_start_utc": (endpoint - timedelta(days=30)).isoformat(),
            "candidate_future_30d_ndmi": c.ndmi_median_mean.to_numpy(dtype=float),
            "target_valid_area_m2": c.valid_area_m2.to_numpy(dtype=float),
            "target_support_to_aoi_ratio": c.support_to_aoi_ratio.to_numpy(dtype=float),
            "target_latest_pixel_age_days": c.latest_pixel_age_mean_days.to_numpy(dtype=float),
            "target_median_pixel_age_days": c.median_pixel_age_mean_days.to_numpy(dtype=float),
            "target_valid_observation_count": c.valid_observation_count_mean.to_numpy(dtype=float),
            "target_batch_latest_acquisition_utc": c.source_acquisition_latest_utc.fillna(
                ""
            ).to_numpy(),
        }
    )
    if not pd.to_datetime(c.window_start_utc, utc=True).eq(endpoint - timedelta(days=30)).all():
        raise ValueError("Future summary window differs")
    latest = pd.to_datetime(c.source_acquisition_latest_utc, utc=True, format="ISO8601")
    if not ((latest.ge(endpoint - timedelta(days=30)) & latest.lt(endpoint)) | latest.isna()).all():
        raise ValueError("Future target contains an acquisition outside its interval")
    targets["target_observed"] = np.isfinite(targets.candidate_future_30d_ndmi)
    targets["target_support_ratio_above_one"] = targets.target_support_to_aoi_ratio.gt(1 + 1e-7)
    targets["crosses_calendar_year"] = issue.year != endpoint.year
    for frame in (inputs, targets):
        frame["historical_publication_time_known"] = False
        frame["eligible_for_training"] = False
    return inputs, targets
