from datetime import UTC, date, datetime, timedelta
from io import BytesIO
from types import SimpleNamespace

import numpy as np

from wildfire_risk_prediction import atlas_noaa_fwi
from wildfire_risk_prediction.atlas_noaa_fwi import MAX_RUN_AGE, AtlasNoaaFwi, RegionalForecast

RUN = datetime(2026, 12, 12, tzinfo=UTC)
CREATED = RUN + timedelta(hours=28)
NOW = CREATED + timedelta(hours=4)


def forecast(creation=CREATED):
    return RegionalForecast(
        RUN,
        creation,
        np.array([37.5, 37.0]),
        np.array([28.0, 28.5]),
        np.array([[[18, 22], [12, 0]], [[np.nan, 31], [5, 6]]]),
    )


def test_regional_fwi_matches_location_date_and_retains_zero():
    result = forecast().for_days(
        28.4,
        37.05,
        [date(2026, 12, 12), date(2026, 12, 13), date(2026, 12, 14), date(2026, 12, 15)],
        NOW,
    )
    assert result == {
        "state": "available",
        "provider": "NOAA/CPC · GEFS",
        "grid_degrees": 0.5,
        "run_utc": RUN.isoformat(),
        "created_utc": CREATED.isoformat(),
        "days": {"2026-12-13": 0.0, "2026-12-14": 6.0},
    }
    dates = [date(2026, 12, 13), date(2026, 12, 14)]
    assert forecast().for_days(28.01, 37.49, dates, NOW)["days"] == {"2026-12-13": 18.0}
    assert forecast().for_days(25.0, 37.05, dates, NOW) == {"state": "outside"}


def test_stale_future_and_late_files_do_not_supply_older_dates():
    dates = [date(2026, 12, 13), date(2026, 12, 14)]
    assert forecast().for_days(28.4, 37.05, dates, RUN + MAX_RUN_AGE) == {"state": "stale"}
    assert forecast().for_days(28.4, 37.05, dates, RUN) == {"state": "stale"}
    late = CREATED + timedelta(days=1)
    result = forecast(late).for_days(28.4, 37.05, dates, late)
    assert result["days"] == {"2026-12-14": 6.0}


def test_failed_download_validation_leaves_the_last_cache_in_place(tmp_path, monkeypatch):
    saved = tmp_path / atlas_noaa_fwi.ROLLING_FILE
    saved.write_bytes(b"existing snapshot")
    service = AtlasNoaaFwi(tmp_path, NOW)
    last_forecast = forecast()
    service.forecast = last_forecast

    def invalid_snapshot(_path):
        raise ValueError("bad source file")

    monkeypatch.setattr(
        atlas_noaa_fwi, "latest_filename", lambda _: "gefs_fwi_20261213_00z_ensmean.nc"
    )
    monkeypatch.setattr(
        atlas_noaa_fwi, "download_cycle", lambda _, path: path.write_bytes(b"invalid")
    )
    monkeypatch.setattr(RegionalForecast, "read", invalid_snapshot)
    service._refresh(NOW)
    assert service.forecast is last_forecast
    assert saved.read_bytes() == b"existing snapshot"
    assert list(tmp_path.iterdir()) == [saved]


def test_no_values_never_reports_available():
    assert forecast().for_days(28, 37, [date(2030, 1, 1)], NOW) == {"state": "unavailable"}


def test_bad_catalog_retries_without_waiting_for_next_cycle(tmp_path, monkeypatch):
    opener = SimpleNamespace(open=lambda *a, **k: BytesIO(b'{"dates":[]}'))
    monkeypatch.setattr(atlas_noaa_fwi, "build_opener", lambda *_: opener)
    service = AtlasNoaaFwi(tmp_path, NOW)
    service._refresh(NOW)
    assert not service.refreshing and service.forecast is None
    assert service.check_again == NOW + timedelta(minutes=5)
    service.forecast = forecast()
    monkeypatch.setattr(
        atlas_noaa_fwi, "latest_filename", lambda _: "gefs_fwi_20261212_00z_ensmean.nc"
    )
    service._refresh(NOW)
    assert service.check_again == NOW + timedelta(hours=6)
