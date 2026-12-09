"""Selected research quality masks; future QA is not a predictor."""

import numpy as np
import pandas as pd

from wildfire_risk_prediction.weather_policy import MODEL_FEATURES

REASON_BITS = {
    "future_target_crosses_role_boundary": 1,
    "nonfinite_primary_input": 2,
    "future_target_not_observed": 4,
    "weather_not_primary_full_area": 8,
    "vegetation_support_below_0p8": 16,
}


def selected_masks(inputs, targets, weather, static_finite, within_role):
    """Preserve every key; return selected masks and explicit exclusion reasons."""
    for frame in (targets, weather):
        if (
            len(frame) != len(inputs)
            or not inputs.grid_id.equals(frame.grid_id)
            or not inputs.issue_cutoff_utc.equals(frame.issue_cutoff_utc)
        ):
            raise ValueError("Quality components must have exactly aligned keys")
    static_finite = np.asarray(static_finite)
    if static_finite.dtype != np.bool_ or len(static_finite) != len(inputs):
        raise ValueError("One boolean static-input completeness flag per key required")
    if type(within_role) is not bool:
        raise ValueError("Explicit date role flag required")
    columns = ["known_endpoint_lead_days"] + [
        f"vegetation_{days}d_{name}" for days in (30, 60) for name in ("ndvi", "ndmi")
    ]
    finite = (
        np.isfinite(inputs[columns]).all(axis=1)
        & np.isfinite(weather[MODEL_FEATURES]).all(axis=1)
        & static_finite
    )
    observed = np.isfinite(targets.candidate_future_30d_ndmi)
    if not observed.eq(targets.target_observed).all():
        raise ValueError("Target observability flag changed")
    supports = [
        inputs.vegetation_30d_support_to_aoi_ratio,
        inputs.vegetation_60d_support_to_aoi_ratio,
        targets.target_support_to_aoi_ratio,
    ]
    base = finite & observed & weather.weather_primary_eligible & within_role
    result = inputs[["grid_id", "issue_cutoff_utc"]].copy()
    for threshold, name in [
        (0.5, "sensitivity_0p5"),
        (0.8, "main_0p8"),
        (0.95, "sensitivity_0p95"),
    ]:
        supported = pd.Series(True, index=inputs.index)
        for ratio in supports:
            supported &= ratio.ge(threshold)
        result[name] = base & supported
    reason = np.zeros(len(inputs), dtype=np.uint16)
    conditions = [
        (np.full(len(inputs), not within_role), 1),
        (~finite, 2),
        (~observed, 4),
        (~weather.weather_primary_eligible, 8),
        (~(supports[0].ge(0.8) & supports[1].ge(0.8) & supports[2].ge(0.8)), 16),
    ]
    for condition, bit in conditions:
        reason |= np.asarray(condition, dtype=np.uint16) * bit
    if not np.array_equal(result.main_0p8.to_numpy(), reason == 0):
        raise ValueError("Quality mask differs from exclusion reason bits")
    result["selected_main_exclusion_bits"] = reason
    result["support_ratio_above_one_any"] = (
        inputs.input_support_ratio_above_one_any | targets.target_support_ratio_above_one
    )
    result["training_execution_authorized"] = False
    return result
