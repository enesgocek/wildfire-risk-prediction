"""Versioned new-task gate; the original fire-task final_merge_gate stays unchanged."""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path

from wildfire_risk_prediction import landscape, weather_policy
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.final_merge_gate import review_digest

PARTS = {"weather", "landscape", "vegetation", "observation", "targets"}
SPLIT = "monthly_learning_2018_2021_tuning_2022_assessment_2023"
TASK = "retrospective_monthly_observed_NDMI"


def feature_columns():
    return (
        weather_policy.MODEL_FEATURES
        + landscape.COVER_FEATURES
        + landscape.TERRAIN_FEATURES
        + [f"vegetation_{days}d_{name}" for days in (30, 60) for name in ("ndvi", "ndmi")]
        + ["known_endpoint_lead_days"]
    )


def validate_current_review(review, *, root):
    """Check the new-task protocol and every current manifest/artifact/code binding."""
    if (
        not isinstance(review, dict)
        or review.get("version") != "monthly_ndmi_final_review_v1"
        or review.get("task") != TASK
        or review.get("split") != SPLIT
        or review.get("status") != "all_parts_final_review_passed"
        or review.get("scientific_protocol_status") != "accepted_retrospective_monthly_protocol"
        or review.get("final_test_accessed") is not False
        or review.get("features") != feature_columns()
        or set(review.get("parts", {})) != PARTS
        or set(review.get("component_paths", {})) != PARTS
        or review.get("quality_rule") != "support_0p8_full_weather_with_finite_28_features"
    ):
        raise PermissionError("Complete selected monthly-task final review required")
    bindings = dict(review.get("bindings", {}))
    required = {
        "configs/monthly_ndmi_dataset_protocol_v1.json",
        "src/wildfire_risk_prediction/monthly_ndmi_final_merge_gate.py",
        "scripts/quality/merge_monthly_ndmi_dataset.py",
    }
    if not required <= set(bindings):
        raise PermissionError("Protocol/gate/merger code bindings required")
    for part in review["parts"].values():
        if not isinstance(part, dict) or part.get("status") != "passed" or not part.get("files"):
            raise PermissionError("Every current part must pass with artifact bindings")
        manifest_path, sha = part.get("manifest_path"), part.get("manifest_sha256")
        if not isinstance(manifest_path, str):
            raise PermissionError("Part manifest path required")
        for path, value in {manifest_path: sha, **part["files"]}.items():
            if path in bindings and bindings[path] != value:
                raise PermissionError("Inconsistent artifact identity")
            bindings[path] = value
    for name, path in review["component_paths"].items():
        if path not in review["parts"][name]["files"]:
            raise PermissionError("Each component path must belong to its reviewed part")
    root = Path(root).resolve()

    def check_file(name, sha):
        path = (root / name).resolve()
        if (
            not path.is_relative_to(root)
            or not isinstance(sha, str)
            or not re.fullmatch(r"[0-9a-f]{64}", sha)
            or not path.is_file()
            or digest(path) != sha
        ):
            raise PermissionError("Current review artifact or code identity mismatch")
        return path

    for name, sha in bindings.items():
        check_file(name, sha)
    # Source ledgers bind the original local bytes as well as the final parts.
    for ledger in review.get("source_ledgers", []):
        name = ledger.get("path")
        if name not in bindings:
            raise PermissionError("A transitive source ledger must itself be hash-bound")
        path = check_file(name, bindings[name])
        if ledger.get("format") == "jsonl_path_sha256":
            entries = [json.loads(line) for line in path.read_text().splitlines()]
            entries = [(entry["path"], entry["sha256"]) for entry in entries]
        elif ledger.get("format") == "json_path_sha256_mapping":
            entries = json.loads(path.read_text()).items()
        else:
            raise PermissionError("Unknown transitive source ledger format")
        for source, sha in entries:
            check_file(source, sha)
    return True


def require_final_merge_approval(review, approval, *, root):
    """Programming guard, not authentication or independent scientific validation."""
    validate_current_review(review, root=root)
    if (
        not isinstance(approval, dict)
        or approval.get("decision") != "approve_final_merge"
        or approval.get("approved_by") != "user"
        or approval.get("source") != "explicit_user_message"
        or approval.get("review_sha256") != review_digest(review)
    ):
        raise PermissionError("Explicit user approval of this exact monthly final review required")
    try:
        stamp = datetime.fromisoformat(approval["approved_at_utc"].replace("Z", "+00:00"))
        if stamp.utcoffset() != timedelta(0):
            raise ValueError("UTC approval time required")
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        raise PermissionError("A recorded UTC explicit-user approval time is required") from error
    return True
