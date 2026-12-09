"""Last-observed-summary reference and index-error arithmetic; no fitted model."""

import numpy as np


def persistence_reference(past_ndmi, future_ndmi):
    """Assume the future 30-day NDMI summary equals the past 30-day summary."""
    past = np.asarray(past_ndmi, dtype=np.float64)
    actual = np.asarray(future_ndmi, dtype=np.float64)
    if past.ndim != 1 or actual.ndim != 1 or past.shape != actual.shape or not past.size:
        raise ValueError("Nonempty aligned one-dimensional arrays are required")
    if not np.isfinite(past).all() or not np.isfinite(actual).all():
        raise ValueError("Missing or infinite primary observations cannot be scored")
    if np.any(np.abs(past) > 1 + 1e-7) or np.any(np.abs(actual) > 1 + 1e-7):
        raise ValueError("NDMI observations must be in the existing index bounds")
    predicted = past.copy()
    error = predicted - actual
    return predicted, {
        "rows": int(past.size),
        "mae": float(np.abs(error).mean()),
        "rmse": float(np.sqrt(np.square(error).mean())),
        "unit": "NDMI_index_units",
    }
