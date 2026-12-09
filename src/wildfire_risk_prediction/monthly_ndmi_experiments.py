"""Target transforms and training-only references for authorized NDMI experiments."""

import numpy as np
import pandas as pd


def learning_target(frame, target, mode):
    actual = frame[target].to_numpy(dtype=np.float64)
    if mode == "direct":
        return actual
    if mode == "delta_from_past_30d_ndmi":
        return actual - frame.vegetation_30d_ndmi.to_numpy(dtype=np.float64)
    raise ValueError("Unknown target transform")


def restore_ndmi(predicted, frame, mode):
    predicted = np.asarray(predicted, dtype=np.float64)
    if mode == "delta_from_past_30d_ndmi":
        return predicted + frame.vegetation_30d_ndmi.to_numpy(dtype=np.float64)
    if mode == "direct":
        return predicted
    raise ValueError("Unknown prediction transform")


def seasonal_reference(learning, evaluation, target):
    """Fit averages on learning targets only; evaluation targets are never read."""
    train = learning[["grid_id", target]].copy()
    train["month"] = pd.to_datetime(learning.issue_cutoff_utc, utc=True).dt.month
    month = pd.to_datetime(evaluation.issue_cutoff_utc, utc=True).dt.month
    groups = train.groupby(["grid_id", "month"])[target].mean()
    lookup = pd.MultiIndex.from_arrays([evaluation.grid_id, month], names=["grid_id", "month"])
    values = groups.reindex(lookup).to_numpy()
    missing = ~np.isfinite(values)
    fallback_count = int(missing.sum())
    global_month = month.map(train.groupby("month")[target].mean()).to_numpy()
    values[missing] = global_month[missing]
    values[~np.isfinite(values)] = train[target].mean()
    if not np.isfinite(values).all():
        raise ValueError("Seasonal reference lacks finite learning targets")
    return values, {"grid_month_fallback_rows": fallback_count}


def internal_time_frames(learning):
    issue = pd.to_datetime(learning.issue_cutoff_utc, utc=True)
    future = pd.to_datetime(learning.future_cutoff_utc, utc=True)
    boundary = pd.Timestamp("2021-01-01", tz="UTC")
    train = learning.loc[(issue < boundary) & (future <= boundary)].copy()
    evaluation = learning.loc[(issue >= boundary) & (issue.dt.year == 2021)].copy()
    if (
        train.empty
        or evaluation.empty
        or not (pd.to_datetime(train.future_cutoff_utc, utc=True) <= boundary).all()
    ):
        raise ValueError("Invalid internal chronological split")
    return train, evaluation


def feature_subset(features, kind):
    if kind == "full":
        return list(features)
    if kind == "without_weather":
        return list(features[11:])
    if kind == "vegetation_and_lead_only":
        return [
            f for f in features if f.startswith("vegetation_") or f == "known_endpoint_lead_days"
        ]
    raise ValueError("Unknown feature group")
