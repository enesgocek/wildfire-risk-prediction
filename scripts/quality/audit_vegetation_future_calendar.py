"""Read back proposed dates/counts independently; never materialize target values."""

import argparse
import hashlib
import io
import json
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
SCOPE = (
    ROOT / "outputs/reports/dataset/water_scope_v1/20261014T185242Z_f2e469bd/grid_water_scope.csv"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    begun = time.monotonic()
    source = args.source.resolve()
    permitted = (ROOT / "outputs/reports/dataset/full_vegetation_source_audit_v1").resolve()
    if source.parent != permitted:
        raise ValueError("Only a full local source-audit output is permitted")
    receipt = json.loads((source / "readback.json").read_text(encoding="utf-8"))
    if receipt["status"] != "all_355_sources_and_raw_integrals_checked_no_targets_admitted":
        raise ValueError("Full source check did not finish")
    code = {
        "producer_sha256": ROOT / "scripts/quality/audit_all_vegetation_sources.py",
        "integrity_helper_sha256": (
            ROOT / "src/wildfire_risk_prediction/vegetation_source_integrity.py"
        ),
    }
    if any(digest(path) != receipt[key] for key, path in code.items()):
        raise ValueError("Source-audit code identity changed")
    for name, sha in receipt["artifacts"].items():
        if name not in {"snapshot_checks.parquet", "future_calendar_proposal.parquet"}:
            raise ValueError("Unexpected artifact")
        if digest(source / name) != sha:
            raise ValueError("Source-audit artifact changed")
    if digest(source / "source_pins.jsonl") != receipt["source_pins_sha256"]:
        raise ValueError("Source pins changed")
    pins = {
        row["path"].replace("\\", "/"): row["sha256"]
        for row in map(json.loads, (source / "source_pins.jsonl").read_text().splitlines())
    }
    snapshots = pd.read_parquet(source / "snapshot_checks.parquet")
    pairs = pd.read_parquet(source / "future_calendar_proposal.parquet")
    snapshots["date"] = pd.to_datetime(snapshots.cutoff, utc=True)
    if (
        len(snapshots) != 710
        or snapshots.duplicated(["date", "window_days"]).any()
        or set(snapshots.window_days) != {30, 60}
        or not snapshots.source_cells.eq(2899).all()
        or not snapshots.scope_cells.eq(2889).all()
    ):
        raise ValueError("Snapshot key/scope contract failed")
    dates = sorted(snapshots.date.unique())
    expected = {}
    for date in dates:
        later = [other for other in dates if other >= date + timedelta(days=30)]
        if later:
            expected[date] = min(later)
    issues = pd.to_datetime(pairs.issue_cutoff, utc=True)
    futures = pd.to_datetime(pairs.future_cutoff, utc=True)
    starts = pd.to_datetime(pairs.future_window_start, utc=True)
    if len(pairs) != len(expected) or issues.duplicated().any():
        raise ValueError("Future proposal keys differ from the full calendar")
    if set(issues) != set(expected):
        raise ValueError("Future proposal issue dates differ")
    if not all(future == expected[issue] for issue, future in zip(issues, futures, strict=True)):
        raise ValueError("An endpoint is not the first scheduled nonoverlapping endpoint")
    if (
        not (starts >= issues).all()
        or not (futures - starts).eq(timedelta(days=30)).all()
        or not (futures - issues).dt.days.eq(pairs.lead_days).all()
        or not pairs.input_target_time_overlap_days.eq(0).all()
        or not pairs.target_window_days.eq(30).all()
        or pairs.target_selected_by_QA_or_outcome.any()
        or pairs.target_accepted.any()
        or not (issues.dt.year != futures.dt.year).eq(pairs.crosses_calendar_year).all()
        or not issues.dt.year.between(2018, 2023).all()
        or not futures.dt.year.between(2018, 2023).all()
    ):
        raise ValueError("Future interval/role/split contract failed")
    if digest(SCOPE) != "5ab988c0b59a51a92763187359bb84588929f95926d827d6e5d177a8aa329946":
        raise ValueError("Retained scope changed")
    scope = pd.read_csv(SCOPE)
    kept = set(scope.loc[scope.water_scope_included, "grid_id"])
    sample = set(np.linspace(0, len(pairs) - 1, 20, dtype=int).tolist())
    crossings = np.flatnonzero(pairs.crosses_calendar_year.to_numpy())
    if len(crossings):
        sample.add(int(crossings[0]))
    cache = {}
    sampled_tables = {}

    def table_at(date):
        if date not in cache:
            if time.monotonic() - begun > 180:
                raise TimeoutError("Independent calendar audit exceeded local 180s window")
            path = (
                ROOT
                / "data/interim/vegetation/full_grid_v1"
                / (date.strftime("%Y-%m-%d") + "_b64")
                / "snapshots.csv"
            )
            key = path.relative_to(ROOT).as_posix()
            content = path.read_bytes()
            sha = hashlib.sha256(content).hexdigest()
            if sha != pins[key]:
                raise ValueError("Sample table differs from the complete source audit")
            sampled_tables[key] = sha
            frame = pd.read_csv(io.BytesIO(content))
            cache[date] = frame.loc[frame.grid_id.isin(kept)].set_index(["grid_id", "window_days"])
        return cache[date]

    for index in sorted(sample):
        row = pairs.iloc[index]
        current = table_at(issues.iloc[index])
        future = table_at(futures.iloc[index]).xs(30, level="window_days").sort_index()
        a = current.xs(30, level="window_days").sort_index()
        b = current.xs(60, level="window_days").sort_index()
        assert a.index.equals(b.index) and a.index.equals(future.index)
        finite = a.ndmi_median_mean.notna() & b.ndmi_median_mean.notna()
        for fraction, label in [(0, "positive"), (0.5, "0p5"), (0.8, "0p8"), (0.95, "0p95")]:
            counts = [part.support_to_aoi_ratio for part in (a, b, future)]
            masks = [c.gt(0) if fraction == 0 else c.ge(fraction) for c in counts]
            actual = int((finite & masks[0] & masks[1] & masks[2]).sum())
            if actual != row["input_future_support_" + label + "_cells"]:
                raise ValueError("Independent source-based support count differs")
        actual_future = int((future.ndmi_median_mean.notna() & future.valid_area_m2.gt(0)).sum())
        if actual_future != row.future_finite_NDMI_positive_support_cells:
            raise ValueError("Independent future observation count differs")
    for label in ("positive", "0p5", "0p8", "0p95"):
        counts = pairs["input_future_support_" + label + "_cells"]
        if not counts.between(0, pairs.future_finite_NDMI_positive_support_cells).all():
            raise ValueError("Support counts outside theoretical bounds")
    if not (
        pairs.input_future_support_positive_cells.ge(pairs.input_future_support_0p5_cells).all()
        and pairs.input_future_support_0p5_cells.ge(pairs.input_future_support_0p8_cells).all()
        and pairs.input_future_support_0p8_cells.ge(pairs.input_future_support_0p95_cells).all()
    ):
        raise ValueError("Support sensitivity counts are not monotone")
    output = (
        ROOT
        / "outputs/reports/dataset/vegetation_future_calendar_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "readback.json",
        {
            "status": "calendar_and_sampled_support_checked_not_target_acceptance",
            "created_at_utc": datetime.now(UTC).isoformat(),
            "producer_sha256": digest(Path(__file__)),
            "source_receipt_sha256": digest(source / "readback.json"),
            "all_calendar_rows_checked": len(pairs),
            "source_count_pairs_independently_checked": len(sample),
            "source_tables_independently_read": len(cache),
            "sampled_table_sha256": sampled_tables,
            "cross_year_issues_needing_split_purge": int(pairs.crosses_calendar_year.sum()),
            "lead_days": sorted(pairs.lead_days.unique().tolist()),
            "support_sensitivity_totals_not_labels": {
                label: int(pairs["input_future_support_" + label + "_cells"].sum())
                for label in ("positive", "0p5", "0p8", "0p95")
            },
            "elapsed_seconds": time.monotonic() - begun,
            "new_labels_model_fit_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("calendar_and_sampled_support_checked_not_target_acceptance", flush=True)


if __name__ == "__main__":
    main()
