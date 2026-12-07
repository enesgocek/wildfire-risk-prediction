"""Audit the stopped spatial diagnostic without treating partial cells as complete."""

import json
import warnings
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
RUN = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00"


def main():
    report = json.loads((RUN / "readback.json").read_bytes())
    if report["status"] != "stopped_partial_outputs_retained_no_feature_admission":
        raise ValueError("Unexpected partial-run status")
    for name, sha in report["input_sha256"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("Changed run input")
    for name, sha in report["artifact_sha256"].items():
        if digest(RUN / name) != sha:
            raise ValueError("Changed retained artifact")
    parent = json.loads((RUN / "launcher_receipt.json").read_bytes())
    if parent["closed_child_log_sha256"] != digest(RUN / "child.log"):
        raise ValueError("Changed closed log")
    if not (
        report["elapsed_seconds"] < 900
        and report["body_bytes"] < 268435456
        and report["HTTP_attempts"] < 2048
    ):
        raise ValueError("Original budget exceeded")
    catalogs = json.loads((RUN / "public_catalogs.json").read_bytes())
    target = datetime(2022, 7, 1, tzinfo=UTC)
    for rows in catalogs.values():
        for scene in rows:
            if (
                not target - timedelta(days=60)
                <= datetime.fromisoformat(scene["datetime"])
                < target
            ):
                raise ValueError("Outside approved scientific period")
    summaries = json.loads((RUN / "summaries.json").read_bytes())
    for row in summaries:
        folder = RUN / row["grid_id"]
        with np.load(folder / "weights.npz", allow_pickle=False) as f:
            weights = f["area_m2"]
        grid = json.loads((folder / "grid.json").read_bytes())
        if abs(weights.sum() - grid["AOI_area_m2"]) > 1e-5:
            raise ValueError("AOI partition mismatch")
        scenes = [
            s
            for s in catalogs[row["grid_id"]]
            if datetime.fromisoformat(s["datetime"]) >= target - timedelta(days=row["window_days"])
        ]
        arrays = []
        for scene in scenes:
            with np.load(folder / (scene["id"] + ".npz"), allow_pickle=False) as f:
                arrays.append((f["ndvi"], f["ndmi"]))
        if len(arrays) != row["scenes"]:
            raise ValueError("Incomplete cell summary")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            medians = [np.nanmedian(np.stack([a[i] for a in arrays]), axis=0) for i in range(2)]
        valid = np.isfinite(medians[0]) & np.isfinite(medians[1])
        support = sum(weights[valid].tolist())
        if abs(support - row["local_support_m2"]) > 1e-6:
            raise ValueError("Support mismatch")
        for index, field in enumerate(("ndvi", "ndmi")):
            value = sum((medians[index][valid] * weights[valid]).tolist()) / support
            if abs(value - row["local_" + field]) > 1e-12:
                raise ValueError("Independent summary mismatch")
    invalid = RUN / "range_d86d7c60915b0f51ecc2_0_12350.bin"
    if not invalid.read_bytes().lstrip().lower().startswith(b"<!do"):
        raise ValueError("Invalid-raster diagnosis changed")
    network = json.loads((RUN / "network_checkpoint.json").read_bytes())
    if (
        network["body_bytes"] != report["body_bytes"]
        or network["request_attempts"] != report["HTTP_attempts"]
    ):
        raise ValueError("Counter readback mismatch")
    out = (
        BASE
        / "landsat_spatial_partial_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    result = {
        "status": "four_summaries_verified_spatial_pilot_incomplete_not_equivalence",
        "analysis_date": "2026-12-07",
        "upstream_sha256": digest(RUN / "readback.json"),
        "auditor_sha256": digest(Path(__file__)),
        "completed_cell_summaries": len(summaries),
        "all_four_provinces_complete": False,
        "bad_response_bytes": invalid.stat().st_size,
        "bad_response_sha256": digest(invalid),
        "counter_prefix_HTTP_not_in_proxy_ledger": network["request_attempts"]
        - len(network["ledger"]),
        "counter_prefix_body_bytes_inferred_not_separately_logged": network["body_bytes"]
        - sum(x["bytes"] for x in network["ledger"]),
        "new_features_models_labels_or_final_merge": False,
    }
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix(), flush=True)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
