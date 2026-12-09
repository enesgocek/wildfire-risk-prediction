"""Manual training input guards and continuous-index error arithmetic."""

import numpy as np
import pandas as pd


def validate_role_frame(frame, features, target, role, years, count):
    """Reject wrong roles, time periods, missingness and duplicate cell-times."""
    if len(frame) != count or not len(frame):
        raise ValueError("Role row count changed")
    if len(features) != 28 or len(set(features)) != 28 or target in features:
        raise ValueError("Expected the approved 28 distinct predictors without the target")
    if not frame.role.eq(role).all() or not frame.main_0p8.eq(True).all():
        raise ValueError("Role or primary quality selection changed")
    times = pd.to_datetime(frame.issue_cutoff_utc, utc=True)
    if times.isna().any() or set(times.dt.year) != set(years):
        raise ValueError("Time split changed")
    if frame.grid_id.isna().any() or frame.duplicated(["grid_id", "issue_cutoff_utc"]).any():
        raise ValueError("Missing or duplicate cell-time key")
    if not np.isfinite(frame[features + [target]].to_numpy(dtype=np.float64)).all():
        raise ValueError("Primary model input or target is not finite")
    if np.any(np.abs(frame[target].to_numpy(dtype=np.float64)) > 1 + 1e-7):
        raise ValueError("Observed target is outside the existing NDMI bounds")


def regression_errors(actual, predicted):
    """Score raw continuous predictions; do not clip or turn them into classes."""
    actual = np.asarray(actual, dtype=np.float64)
    predicted = np.asarray(predicted, dtype=np.float64)
    if actual.ndim != 1 or actual.shape != predicted.shape or not actual.size:
        raise ValueError("Nonempty aligned vectors are required")
    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("Nonfinite values cannot be scored")
    error = predicted - actual
    return {
        "rows": int(actual.size),
        "mae": float(np.abs(error).mean()),
        "rmse": float(np.sqrt(np.square(error).mean())),
        "unit": "NDMI_index_units",
    }
