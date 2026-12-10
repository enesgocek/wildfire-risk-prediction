from datetime import UTC, datetime

import pytest

from scripts.quality.prepare_gfs_monthly_ndmi_weather import RAIN, message_ranges, stored_before


def test_daily_precipitation_selects_full_accumulation_only():
    inventory = (
        b"1:0:d=2022063000:APCP:surface:18-24 hour acc fcst:\n"
        b"2:64:d=2022063000:APCP:surface:0-1 day acc fcst:\n"
        b"3:120:d=2022063000:LAND:surface:24 hour fcst:\n"
    )
    date = datetime(2022, 7, 1, tzinfo=UTC)
    assert message_ranges(inventory, date, {"rain_mm": RAIN}) == {
        "rain_mm": (64, 120, "[kg/(m^2)]")
    }


def test_weather_file_must_exist_before_cutoff():
    date = datetime(2022, 7, 1, tzinfo=UTC)
    assert stored_before({"Last-Modified": "Thu, 30 Jun 2022 03:40:46 GMT"}, date) == (
        "2022-06-30T03:40:46+00:00"
    )
    with pytest.raises(ValueError, match="source_after_issue"):
        stored_before({"Last-Modified": "Fri, 01 Jul 2022 00:01:00 GMT"}, date)
