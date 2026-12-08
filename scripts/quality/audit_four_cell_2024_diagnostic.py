"""Independent local audit of the bounded 2024 sample and its retained 2022 pairs."""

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


def require(ok, code):
    if not ok:
        raise ValueError(code)


def main():
    run = (ROOT / sys.argv[1]).resolve()
    require(
        (
            run.is_relative_to(BASE / "four_cell_2024_diagnostic_v1")
            or run.is_relative_to(BASE / "four_cell_2024_continuation_v1")
        ),
        "scope",
    )
    report = json.loads((run / "readback.json").read_bytes())
    for name, sha in report["artifact_sha256"].items():
        require(digest(run / name) == sha, "artifact_identity")
    for name, sha in report["input_sha256"].items():
        require(digest(ROOT / name) == sha, "input_identity")
    decision = json.loads((run / "execution.json").read_bytes())
    ledger = json.loads((run / "network_checkpoint.json").read_bytes())
    require(
        sum(x["bytes"] for x in ledger["ledger"]) + decision["prior_probe_body_bytes"]
        == report["body_bytes"]
        == ledger["body_bytes"],
        "body_ledger",
    )
    require(
        [x["request"] for x in ledger["ledger"]]
        == list(range(decision["prior_probe_request_attempts"] + 1, report["HTTP_attempts"] + 1)),
        "request_ledger",
    )
    require(
        report["body_bytes"] < decision["max_body_bytes"]
        and report["HTTP_attempts"] < decision["max_requests"]
        and report["elapsed_seconds"] < decision["max_seconds"],
        "limits",
    )
    launch = json.loads((run / "launcher_receipt.json").read_bytes())
    require(
        launch["returncode"] == 0
        and launch["closed_child_log_sha256"] == digest(run / "child.log"),
        "closed_log",
    )
    catalog = json.loads((run / "public_catalogs.json").read_bytes())
    rows = json.loads((run / "summaries.json").read_bytes())
    target = datetime(2024, 7, 1, tzinfo=UTC)
    require(
        len(rows) == 8 and len(catalog) == 4 and report["stop_code"] is None, "complete_four_cells"
    )
    paths = {f"{grid}/{s['id']}.npz" for grid, scenes in catalog.items() for s in scenes}
    require(paths == set(report["complete_scene_arrays"]), "all_scenes_retained")
    require(len({s["id"] for scenes in catalog.values() for s in scenes}) <= 40, "unique_limit")
    comparison = []
    old = BASE / "landsat_manual_continuation_v2/20261208T122339Z_46c06292"
    old_rows = json.loads((old / "summaries.json").read_bytes())
    for row in rows:
        grid, days = row["grid_id"], row["window_days"]
        require(days in (30, 60) and row["feature_admitted"] is False, "window_contract")
        with np.load(run / grid / "weights.npz", allow_pickle=False) as z:
            w = z["area_m2"]
        require(
            digest(run / grid / "weights.npz") == digest(old / grid / "weights.npz"), "paired_grid"
        )
        selected = [
            s
            for s in catalog[grid]
            if target - timedelta(days=days) <= datetime.fromisoformat(s["datetime"]) < target
        ]
        values = {key: [] for key in ("ndvi", "ndmi")}
        for s in catalog[grid]:
            stamp = datetime.fromisoformat(s["datetime"])
            require(target - timedelta(days=60) <= stamp < target, "past_only")
            require(all("?" not in u for u in s["assets"].values()), "unsigned_retained_urls")
        for s in selected:
            with np.load(run / grid / (s["id"] + ".npz"), allow_pickle=False) as z:
                for key in values:
                    a = z[key]
                    require(a.shape == w.shape, "shape")
                    require(np.all(np.abs(a[np.isfinite(a)]) <= 1 + 1e-12), "index_range")
                    values[key].append(a)
        require(len(selected) == row["scenes"] and len(selected) > 0, "scene_count")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = {key: np.nanmedian(np.stack(a), axis=0) for key, a in values.items()}
        mask = np.isfinite(med["ndvi"]) & np.isfinite(med["ndmi"])
        support = float(w[mask].sum())
        require(support == row["local_support_m2"], "support")
        require(
            0 <= row["support_fraction"] <= 1
            and abs(support / w.sum() - row["support_fraction"]) < 1e-12,
            "support_fraction",
        )
        for key, a in med.items():
            if support:
                require(
                    abs(float(np.sum(a[mask] * w[mask]) / support) - row["local_" + key]) < 1e-12,
                    "weighted_median_summary",
                )
            else:
                require(row["local_" + key] is None, "missing_not_zero")
        earlier = next(r for r in old_rows if (r["grid_id"], r["window_days"]) == (grid, days))
        comparison.append(
            dict(
                grid_id=grid,
                window_days=days,
                local_2022_ndvi=earlier["local_ndvi"],
                local_2024_ndvi=row["local_ndvi"],
                local_2022_ndmi=earlier["local_ndmi"],
                local_2024_ndmi=row["local_ndmi"],
                support_fraction_2024=row["support_fraction"],
                interpretation="descriptive_different_years_not_accuracy",
            )
        )
    out = (
        BASE
        / "four_cell_2024_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    result = dict(
        status="eight_windows_verified_separate_local_method_only",
        source_readback_sha256=digest(run / "readback.json"),
        producer_sha256=digest(Path(__file__)),
        paired_2022_readback_sha256=digest(old / "readback.json"),
        cell_scene_matches=len(paths),
        summary_count=8,
        body_bytes=report["body_bytes"],
        HTTP_attempts=report["HTTP_attempts"],
        support_fraction_range=[
            min(r["support_fraction"] for r in rows),
            max(r["support_fraction"] for r in rows),
        ],
        comparison=comparison,
        equivalence_or_full_2024_or_fire_target_admission=False,
    )
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps({k: v for k, v in result.items() if k != "comparison"}))


if __name__ == "__main__":
    main()
