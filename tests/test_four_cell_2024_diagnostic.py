"""Retrospective window bounds, weighted summaries and unsupported windows."""

import importlib.util
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

from wildfire_risk_prediction.landsat_local_pilot import PilotStop

spec = importlib.util.spec_from_file_location(
    "four_2024",
    Path(__file__).resolve().parents[1] / "scripts/quality/run_four_cell_2024_diagnostic.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
TARGET = datetime(2024, 7, 1, tzinfo=UTC)


def test_future_and_cutoff_scenes_do_not_enter_window():
    scenes = [
        dict(id="past", datetime="2024-06-01T00:00:00+00:00"),
        dict(id="cutoff", datetime=TARGET.isoformat()),
        dict(id="future", datetime="2024-07-02T00:00:00+00:00"),
    ]
    row = module.summarize(
        "grid",
        30,
        scenes,
        {"past": (np.array([[0.2, 0.6]]), np.array([[0.1, 0.3]]))},
        np.array([[1, 3]]),
        TARGET,
    )
    assert row["scenes"] == 1
    assert row["local_ndvi"] == pytest.approx(0.5)
    assert row["local_ndmi"] == pytest.approx(0.25)
    assert row["feature_admitted"] is False


def test_no_acquisitions_is_not_a_complete_window():
    with pytest.raises(PilotStop, match="no_scene_in_window"):
        module.summarize("grid", 30, [], {}, np.ones((1, 1)), TARGET)


def test_no_valid_pixels_preserves_missing_values():
    scenes = [dict(id="past", datetime="2024-06-01T00:00:00+00:00")]
    row = module.summarize(
        "grid",
        30,
        scenes,
        {"past": (np.full((1, 1), np.nan), np.full((1, 1), np.nan))},
        np.ones((1, 1)),
        TARGET,
    )
    assert row["support_fraction"] == 0
    assert row["local_ndvi"] is None and row["local_ndmi"] is None
