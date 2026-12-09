"""Streaming CSV/Parquet parity for a delivered dataset; no model operations."""

import numpy as np
import pandas as pd
import pyarrow.parquet as pq


def compare_csv_parquet(csv_path, parquet_path):
    """Detect value, order, schema, truncated-tail and extra-tail differences."""
    rows, max_numeric_difference = 0, 0.0
    with pd.read_csv(csv_path, iterator=True, float_precision="round_trip") as csv:
        for batch in pq.ParquetFile(parquet_path).iter_batches(batch_size=65536):
            expected = batch.to_pandas().reset_index(drop=True)
            try:
                actual = csv.get_chunk(len(expected)).reset_index(drop=True)
            except StopIteration as error:
                raise ValueError("CSV ended before Parquet") from error
            pd.testing.assert_frame_equal(
                actual, expected, check_dtype=False, check_exact=False, rtol=1e-12, atol=1e-12
            )
            numeric = expected.select_dtypes(include="number").columns
            if len(numeric):
                diff = np.abs(
                    actual[numeric].to_numpy(dtype=float) - expected[numeric].to_numpy(dtype=float)
                )
                finite = diff[np.isfinite(diff)]
                if finite.size:
                    max_numeric_difference = max(max_numeric_difference, float(finite.max()))
            rows += len(expected)
        try:
            trailing = csv.get_chunk(1)
        except StopIteration:
            trailing = None
        if trailing is not None and not trailing.empty:
            raise ValueError("CSV contains rows beyond Parquet")
    return {"rows_compared": rows, "max_absolute_numeric_difference": max_numeric_difference}
