"""One-to-one inspection assembly with explicit protection against label promotion."""

import numpy as np
import pandas as pd

KEYS = ["grid_id", "prediction_timestamp_utc"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def assemble_inspection(features, provenance, memberships):
    """Join one existing experimental cohort; never approve a labelled training dataset."""
    require(len(features) > 0, "Empty inspection cohort")
    for table in (features, provenance, memberships):
        require(set(KEYS).issubset(table), "Missing key column")
        require(not table[KEYS].isna().any().any(), "Missing key")
        require(not table.duplicated(KEYS).any(), "Duplicate key")
        require(len(table) == len(features), "Different key count")
    dates = pd.to_datetime(features.prediction_timestamp_utc, utc=True, format="ISO8601")
    require(dates.dt.year.between(2018, 2022).all(), "Outside existing experimental period")
    require((dates == dates.dt.normalize()).all(), "Unexpected prediction hour")
    require(
        memberships.target.isna().all() and memberships.accepted_L_membership.isna().all(),
        "Cannot promote proposal membership to true target or L",
    )
    require(
        memberships.daily_observation_status.eq("unknown").all(),
        "Observation acceptance is outside this assembly",
    )
    require(
        memberships.negative_label_permitted.eq(False).all(),
        "Unknown observations cannot become negative labels",
    )
    require(
        memberships.role_is_model_training_permission.eq(False).all(),
        "Inspection roles are not training authorization",
    )
    fields = [c for c in features if c not in KEYS]
    require(len(fields) == 27, "Expected existing 27-field schema")
    require(not np.isinf(features[fields].to_numpy(dtype=float)).any(), "Infinite feature")
    combined = features.copy()
    for table in (provenance, memberships):
        overlap = (set(combined) & set(table)) - set(KEYS)
        require(not overlap, "Unexpected metadata/feature column collision")
        combined = combined.merge(
            table, on=KEYS, how="left", validate="one_to_one", indicator=True, sort=False
        )
        require(combined._merge.eq("both").all(), "Unmatched inspection key")
        combined = combined.drop(columns="_merge")
    require(combined[KEYS].equals(features[KEYS].reset_index(drop=True)), "Changed key order")
    missing = combined[fields].isna().sum(axis=1)
    require((missing == combined.missing_feature_count).all(), "Missingness metadata changed")
    for name, strict in (
        ("weather_source_last_timestamp_utc", True),
        ("weather_source_window_end_exclusive_utc", False),
        ("vegetation_30d_snapshot_cutoff_utc", False),
        ("vegetation_30d_source_acquisition_latest_utc", True),
        ("vegetation_60d_snapshot_cutoff_utc", False),
        ("vegetation_60d_source_acquisition_latest_utc", True),
    ):
        present = combined[name].notna()
        stamps = pd.to_datetime(combined.loc[present, name], utc=True, format="ISO8601")
        before = stamps < dates[present] if strict else stamps <= dates[present]
        require(before.all(), "Source time exceeds prediction cutoff")
    return combined
