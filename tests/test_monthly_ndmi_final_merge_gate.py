"""New-task assembly still needs explicit approval and unchanged current files."""

import copy
import hashlib
import json

import pytest

from wildfire_risk_prediction import monthly_ndmi_final_merge_gate as gate


def receipts(root):
    paths = [
        "configs/monthly_ndmi_dataset_protocol_v1.json",
        "src/wildfire_risk_prediction/monthly_ndmi_final_merge_gate.py",
        "scripts/quality/merge_monthly_ndmi_dataset.py",
        "part.json",
        "part.parquet",
    ]
    bindings = {}
    for name in paths:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"synthetic unit fixture")
        bindings[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    review = {
        "version": "monthly_ndmi_final_review_v1",
        "task": gate.TASK,
        "split": gate.SPLIT,
        "status": "all_parts_final_review_passed",
        "scientific_protocol_status": "accepted_retrospective_monthly_protocol",
        "final_test_accessed": False,
        "features": gate.feature_columns(),
        "quality_rule": "support_0p8_full_weather_with_finite_28_features",
        "bindings": {key: bindings[key] for key in paths[:3]},
        "parts": {
            part: {
                "status": "passed",
                "manifest_path": "part.json",
                "manifest_sha256": bindings["part.json"],
                "files": {"part.parquet": bindings["part.parquet"]},
            }
            for part in gate.PARTS
        },
        "component_paths": {part: "part.parquet" for part in gate.PARTS},
    }
    approval = {
        "decision": "approve_final_merge",
        "approved_by": "user",
        "source": "explicit_user_message",
        "review_sha256": gate.review_digest(review),
        "approved_at_utc": "2026-12-09T00:00:00Z",
    }
    return review, approval


def test_new_task_receipt_passes_only_with_exact_approval_and_current_files(tmp_path):
    review, approval = receipts(tmp_path)
    assert gate.require_final_merge_approval(review, approval, root=tmp_path)
    with pytest.raises(PermissionError):
        gate.require_final_merge_approval(review, None, root=tmp_path)
    (tmp_path / "part.parquet").write_bytes(b"changed")
    with pytest.raises(PermissionError, match="identity"):
        gate.require_final_merge_approval(review, approval, root=tmp_path)


@pytest.mark.parametrize(
    "problem",
    [
        "wrong_task",
        "old_split",
        "future_QA_feature",
        "missing_part",
        "changed_code",
        "wrong_review_approval",
        "automatic_approval",
        "nonUTC",
        "unknown_component",
    ],
)
def test_stale_wrong_or_automatically_approved_review_is_rejected(tmp_path, problem):
    review, approval = receipts(tmp_path)
    review = copy.deepcopy(review)
    if problem == "wrong_task":
        review["task"] = "fire_probability"
    elif problem == "old_split":
        review["split"] = "train_2018_2023"
    elif problem == "future_QA_feature":
        review["features"].append("target_support_to_aoi_ratio")
    elif problem == "missing_part":
        del review["parts"]["observation"]
    elif problem == "changed_code":
        (tmp_path / "scripts/quality/merge_monthly_ndmi_dataset.py").write_bytes(b"changed")
    elif problem == "wrong_review_approval":
        approval["review_sha256"] = "0" * 64
    elif problem == "automatic_approval":
        approval["source"] = "automated_check"
    elif problem == "nonUTC":
        approval["approved_at_utc"] = "2026-12-09T00:00:00"
    else:
        review["component_paths"]["targets"] = "outside_binding.parquet"
    with pytest.raises(PermissionError):
        gate.require_final_merge_approval(review, approval, root=tmp_path)


def test_changed_original_source_invalidates_an_unchanged_derived_part(tmp_path):
    review, approval = receipts(tmp_path)
    raw = tmp_path / "original.json"
    raw.write_bytes(b"original source")
    ledger = tmp_path / "source_pins.json"
    ledger.write_text(json.dumps({raw.name: hashlib.sha256(raw.read_bytes()).hexdigest()}))
    review["bindings"][ledger.name] = hashlib.sha256(ledger.read_bytes()).hexdigest()
    review["source_ledgers"] = [{"path": ledger.name, "format": "json_path_sha256_mapping"}]
    approval["review_sha256"] = gate.review_digest(review)
    assert gate.require_final_merge_approval(review, approval, root=tmp_path)
    raw.write_bytes(b"changed original source")
    with pytest.raises(PermissionError):
        gate.require_final_merge_approval(review, approval, root=tmp_path)
