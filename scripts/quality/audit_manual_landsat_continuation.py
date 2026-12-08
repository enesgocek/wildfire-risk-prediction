"""Independent file, transfer-ledger, retained-output and aggregate audit."""

import json
import sys
import warnings
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
OLD = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00"


def check(ok, code):
    if not ok:
        raise ValueError(code)


def main():
    run = (ROOT / sys.argv[1]).resolve()
    check(run.is_relative_to(BASE), "scope")
    report = json.loads((run / "readback.json").read_bytes())
    plan = json.loads((run / "plan.json").read_bytes())
    for name, sha in report["artifact_sha256"].items():
        check(digest(run / name) == sha, "artifact_identity")
    for name, sha in plan["code_sha256"].items():
        check(digest(ROOT / name) == sha, "producer_identity")
    check(digest(ROOT / plan["local_band"]) == plan["local_band_sha256"], "local_band")
    launch = json.loads((run / "launcher_receipt.json").read_bytes())
    check(
        launch["returncode"] == 0
        and launch["closed_child_log_sha256"] == digest(run / "child.log"),
        "closed_launcher",
    )
    ledger = json.loads((run / "network_checkpoint.json").read_bytes())
    check(
        [x["request"] for x in ledger["ledger"]]
        == list(range(plan["prior_probe_request_attempts"] + 1, ledger["request_attempts"] + 1)),
        "request_sequence",
    )
    check(
        sum(x["bytes"] for x in ledger["ledger"]) + plan["prior_probe_body_bytes"]
        == ledger["body_bytes"],
        "body_sum",
    )
    check(
        ledger["body_bytes"] == report["cumulative_body_bytes"] < plan["max_body_bytes"],
        "byte_limit",
    )
    check(
        ledger["request_attempts"] == report["cumulative_HTTP_attempts"] < plan["max_requests"],
        "request_limit",
    )
    check(report["session_elapsed_seconds"] < plan["max_seconds"], "session_time")
    check(
        report["summed_probe_elapsed_seconds_excluding_authorized_pause"] < 900, "total_active_time"
    )
    reused = report["reused_scene_arrays"]
    check(
        len(reused) == 19 and all(digest(run / p) == digest(OLD / p) for p in reused),
        "nineteen_retained_arrays",
    )
    catalog = json.loads((OLD / "public_catalogs.json").read_bytes())
    check(digest(OLD / "public_catalogs.json") == plan["catalog_sha256"], "catalog_identity")
    rows = json.loads((run / "summaries.json").read_bytes())
    check(len(rows) == 8 and len(report["new_scene_arrays"]) == 14, "complete_sample")
    old_rows = json.loads((OLD / "summaries.json").read_bytes())
    for old_row in old_rows:
        check(
            next(
                r
                for r in rows
                if (r["grid_id"], r["window_days"]) == (old_row["grid_id"], old_row["window_days"])
            )
            == old_row,
            "four_retained_summaries",
        )
    count = 0
    for row in rows:
        grid, days = row["grid_id"], row["window_days"]
        weights = np.load(run / grid / "weights.npz", allow_pickle=False)["area_m2"]
        selected = [
            s
            for s in catalog[grid]
            if datetime.fromisoformat(s["datetime"])
            >= datetime(2022, 7, 1, tzinfo=UTC) - timedelta(days=days)
        ]
        arrays = [np.load(run / grid / (s["id"] + ".npz"), allow_pickle=False) for s in selected]
        check(len(arrays) == row["scenes"], "scene_count")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = [np.nanmedian(np.stack([a[k] for a in arrays]), axis=0) for k in ("ndvi", "ndmi")]
        valid = np.isfinite(med[0]) & np.isfinite(med[1])
        area = float(weights[valid].sum())
        check(area == row["local_support_m2"], "support_area")
        for k, a in zip(("ndvi", "ndmi"), med, strict=True):
            value = float(np.sum(a[valid] * weights[valid]) / area)
            check(abs(value - row["local_" + k]) < 1e-12, "weighted_summary")
            check(
                abs((value - row["old_" + k]) - row[k + "_local_minus_old"]) < 1e-12,
                "comparison_delta",
            )
        for a in arrays:
            a.close()
        count += 1
    out = (
        BASE
        / "manual_landsat_continuation_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    result = dict(
        status="passed_eight_diagnostic_summaries_not_feature_admission",
        run=run.relative_to(ROOT).as_posix(),
        readback_sha256=digest(run / "readback.json"),
        audited_windows=count,
        retained_arrays=19,
        new_arrays=14,
        cumulative_body_bytes=ledger["body_bytes"],
        cumulative_requests=ledger["request_attempts"],
        max_abs_ndvi_difference=max(abs(r["ndvi_local_minus_old"]) for r in rows),
        max_abs_ndmi_difference=max(abs(r["ndmi_local_minus_old"]) for r in rows),
        producer_sha256=digest(Path(__file__)),
        new_training_or_feature_acceptance=False,
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps(result))


if __name__ == "__main__":
    main()
