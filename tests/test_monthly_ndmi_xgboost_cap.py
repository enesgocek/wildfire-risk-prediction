"""Protect the single-variable comparison and the completed first trial's code."""

import json
from pathlib import Path

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / "configs" / name).read_text(encoding="utf-8"))


def test_cap_comparison_keeps_all_other_parameters_and_data_roles():
    first = read("monthly_ndmi_first_xgboost_v1.json")
    second = read("monthly_ndmi_xgboost_600_v1.json")
    assert first["params"]["n_estimators"] == 300
    assert second["params"] == dict(first["params"], n_estimators=600)
    for key in (
        "release",
        "baseline_result",
        "baseline_result_sha256",
        "learning_years",
        "tuning_years",
        "assessment_values_opened",
        "prediction_rule",
    ):
        assert first[key] == second[key]
    assert not second["assessment_values_opened"]


def test_completed_first_trial_plan_and_runner_remain_byte_identical():
    assert digest(ROOT / "configs/monthly_ndmi_first_xgboost_v1.json") == (
        "efdba92512235e02b8bf0f84bd9417eaf9f859c86f2571110af3b9d46b65efd8"
    )
    assert digest(ROOT / "scripts/training/03_train_first_xgboost.py") == (
        "0e6bb6ec4950c1bb94267ca554e4ae9374b0a64a07135db68ed1dd859210f30e"
    )
