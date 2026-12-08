from datetime import UTC, datetime

import pytest

from wildfire_risk_prediction.target_windows import overlap_days


@pytest.mark.parametrize(
    "past,lead,future,expected",
    [
        (60, 7, 30, 23),
        (60, 14, 30, 16),
        (60, 30, 30, 0),
        (30, 7, 60, 30),
        (60, 30, 60, 30),
        (60, 60, 60, 0),
        (60, 7, 7, 0),
        (60, 14, 14, 0),
    ],
)
def test_nonoverlap_or_overlap_across_leap_day(past, lead, future, expected):
    assert overlap_days(datetime(2020, 2, 28, tzinfo=UTC), past, lead, future) == expected


def test_naive_time_and_invalid_window_rejected():
    with pytest.raises(ValueError, match="Timezone-aware"):
        overlap_days(datetime(2020, 1, 1), 60, 7, 30)
    with pytest.raises(ValueError, match="Positive integer"):
        overlap_days(datetime(2020, 1, 1, tzinfo=UTC), 60, 0, 30)
