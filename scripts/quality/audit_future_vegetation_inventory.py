"""Audit metadata inventory and time overlaps without importing its producer."""

import argparse
import csv
import json
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    run = parser.parse_args().run.resolve()
    run.relative_to(ROOT / "outputs/reports/dataset/future_vegetation_inventory_v1")
    receipt_path = run / "readback.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["new_labels_created"] is False
    assert receipt["2025_final_scientific_values_opened"] is False
    for name, expected in receipt["metadata_and_sample_inputs_sha256"].items():
        relative = (
            (ROOT / name).resolve().relative_to(ROOT / "data/interim/vegetation/full_grid_v1")
        )
        assert relative.parts[0][:4] in {str(y) for y in range(2018, 2024)}
        assert digest(ROOT / name) == expected
    tables = {}
    for name, expected in receipt["artifacts"].items():
        assert digest(run / name) == expected
        with (run / name).open(encoding="utf-8", newline="") as stream:
            tables[name] = list(csv.DictReader(stream))
    inventory = tables["snapshot_inventory.csv"]
    assert len(inventory) == receipt["snapshots_metadata_inventoried"] == 355
    assert len({r["cutoff"] for r in inventory}) == 355
    counts = Counter(r["year"] for r in inventory)
    assert dict(counts) == receipt["snapshot_counts_by_year"]
    assert set(counts) == {str(y) for y in range(2018, 2024)}
    assert sum(r["table_bytes_verified_in_this_run"] == "True" for r in inventory) == 24
    samples = tables["quarterly_support_sample.csv"]
    assert len(samples) == 48
    assert sum(int(r["cells"]) for r in samples) == receipt["sample_cell_window_rows_checked"]
    for r in samples:
        assert 0 <= int(r["cells_with_finite_NDMI_and_positive_support"]) <= int(r["cells"])
    issue = datetime(2022, 6, 1, tzinfo=UTC)
    available = {r["cutoff"] for r in inventory}
    for r in tables["candidate_window_overlap.csv"]:
        lead, width = int(r["lead_days"]), int(r["existing_target_summary_window_days"])
        # Independently enumerate half-open daily bins rather than interval arithmetic.
        past = {(issue - timedelta(days=i)).date() for i in range(1, 61)}
        future = {(issue + timedelta(days=lead - i)).date() for i in range(1, width + 1)}
        expected = len(past & future)
        assert float(r["overlap_with_current_60d_input_days"]) == expected
        assert (r["time_window_disjoint"] == "True") == (expected == 0)
        present = (issue + timedelta(days=lead)).date().isoformat() in available
        assert (
            r["exact_required_future_cutoff_exists_for_example_2022_06_01"] == "True"
        ) == present
        assert r["accepted_target"] == "False"
    output = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "auditor_sha256": digest(Path(__file__)),
        "receipt_sha256": digest(receipt_path),
        "all_inventory_artifact_hashes_and_pinned_input_bytes_verified": True,
        "all_355_snapshot_table_bytes_verified": False,
        "snapshot_year_counts": dict(counts),
        "independent_time_scenarios_checked": 10,
        "new_labels_or_target_admission": False,
    }
    with (run / "independent_audit.json").open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output))


if __name__ == "__main__":
    main()
