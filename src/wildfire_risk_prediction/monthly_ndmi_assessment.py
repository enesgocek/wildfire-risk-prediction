"""Fixed-model assessment helpers; never fit or select a model."""

import numpy as np
import pandas as pd

from wildfire_risk_prediction.monthly_ndmi_baseline import persistence_reference
from wildfire_risk_prediction.monthly_ndmi_training import regression_errors


def compare_predictions(actual, predicted, past_ndmi):
    """Always compare the model and persistence on exactly the same rows."""
    model = regression_errors(actual, predicted)
    _, baseline = persistence_reference(past_ndmi, actual)
    reductions = {
        metric: 100 * (1 - model[metric] / baseline[metric]) if baseline[metric] > 0 else None
        for metric in ("mae", "rmse")
    }
    return {"model": model, "baseline": baseline, "error_reduction_percent": reductions}


def assess_fixed_model(model, frame, features, target, tree_count):
    """Predict once with the already selected trees, then describe monthly errors."""
    if target in features or tree_count <= 0:
        raise ValueError("Target must not be a predictor; selected trees must be positive")
    predicted = model.predict(frame[features], iteration_range=(0, tree_count))
    actual = frame[target].to_numpy(dtype=np.float64)
    past = frame.vegetation_30d_ndmi.to_numpy(dtype=np.float64)
    overall = compare_predictions(actual, predicted, past)
    months = pd.to_datetime(frame.issue_cutoff_utc, utc=True).dt.strftime("%Y-%m").to_numpy()
    if pd.isna(months).any():
        raise ValueError("Month diagnostics need valid issue times")
    by_month = []
    for month in sorted(set(months)):
        mask = months == month
        group = compare_predictions(actual[mask], predicted[mask], past[mask])
        by_month.append(
            {
                "issue_month_utc": month,
                "rows": group["model"]["rows"],
                "model_mae": group["model"]["mae"],
                "baseline_mae": group["baseline"]["mae"],
                "model_rmse": group["model"]["rmse"],
                "baseline_rmse": group["baseline"]["rmse"],
                "mae_error_reduction_percent": group["error_reduction_percent"]["mae"],
            }
        )
    return predicted, overall, by_month
