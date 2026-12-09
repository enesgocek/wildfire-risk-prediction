"""A complete header/count alone must not admit corrupt or truncated CSV delivery."""

import pandas as pd
import pytest

from wildfire_risk_prediction.monthly_ndmi_readback import compare_csv_parquet


def files(tmp_path):
    frame = pd.DataFrame(
        {
            "grid_id": ["a", "b", "c"],
            "value": [0.125, -0.07, 0.3333333333333],
            "main": [True, True, True],
        }
    )
    parquet, csv = tmp_path / "data.parquet", tmp_path / "data.csv"
    frame.to_parquet(parquet, index=False)
    frame.to_csv(csv, index=False)
    return frame, csv, parquet


def test_complete_numeric_roundtrip_passes(tmp_path):
    _, csv, parquet = files(tmp_path)
    result = compare_csv_parquet(csv, parquet)
    assert result["rows_compared"] == 3
    assert result["max_absolute_numeric_difference"] < 1e-12


@pytest.mark.parametrize("mutation", ["value", "reorder", "short", "extra", "column"])
def test_corrupt_delivery_is_rejected(tmp_path, mutation):
    frame, csv, parquet = files(tmp_path)
    if mutation == "value":
        frame.loc[0, "value"] = 0.8
    elif mutation == "reorder":
        frame = frame.iloc[::-1]
    elif mutation == "short":
        frame = frame.iloc[:2]
    elif mutation == "extra":
        frame = pd.concat([frame, frame.iloc[:1]])
    else:
        frame = frame.rename(columns={"value": "different"})
    frame.to_csv(csv, index=False)
    with pytest.raises((AssertionError, ValueError)):
        compare_csv_parquet(csv, parquet)
