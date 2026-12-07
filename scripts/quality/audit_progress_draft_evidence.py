"""Independently count retained CSV inputs and recalculate quoted pair credits."""

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

BASE = Path("outputs/reports/dataset")
CSV = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99/research_review.csv"
PRIMARY = BASE / "primary_weather_rank_run_v1/20261123T143258Z_35678270/metrics.csv"
OVERLAP = BASE / "source_disjoint_frozen_assessment_v1/20261124T031245Z_91cd329d/metrics.csv"
HANDOFF = BASE / "research_model_handoff_v1/20261207T172704Z_effec3df/readback.json"
DICTIONARY = (
    BASE / "working_research_release_v1/20261207T173736Z_3223ddc8"
    "/package/historical/data/feature_dictionary.json"
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main(folder):
    dictionary = json.loads(DICTIONARY.read_text(encoding="utf8"))
    fields = [x["name"] for x in dictionary]
    dynamic = [x["name"] for x in dictionary if x["family"] in ("weather", "vegetation")]
    handoff = json.loads(HANDOFF.read_text(encoding="utf8"))
    totals, by_year, grids, keys = Counter(), defaultdict(Counter), set(), set()
    with CSV.open(encoding="utf8", newline="") as handle:
        reader = csv.DictReader(handle)
        if len(reader.fieldnames) != 106:
            raise ValueError("Wrong inspection column count")
        for row in reader:
            key = row["grid_id"], row["prediction_timestamp_utc"]
            if key in keys:
                raise ValueError("Duplicate cell-day")
            keys.add(key)
            grids.add(key[0])
            year = key[1][:4]
            by_year[year]["rows"] += 1
            totals["rows"] += 1
            present = {f: bool(row[f]) and math.isfinite(float(row[f])) for f in fields}
            if all(present.values()):
                totals["complete27"] += 1
            if all(present[f] for f in dynamic):
                by_year[year]["finite_15_fields"] += 1
                if row["weather_primary_eligible"].lower() == "true":
                    by_year[year]["primary_weather_and_finite_15"] += 1
            missing_weather = any(
                not present[x["name"]] for x in dictionary if x["family"] == "weather"
            )
            missing_vegetation = any(
                not present[x["name"]] for x in dictionary if x["family"] == "vegetation"
            )
            totals["missing_weather"] += missing_weather
            totals["missing_vegetation"] += missing_vegetation
            totals["missing_both"] += missing_weather and missing_vegetation
            if (
                row["target"]
                or row["accepted_L_membership"]
                or row["negative_label_permitted"].lower() != "false"
                or row["daily_observation_status"] != "unknown"
            ):
                raise ValueError("Scientific target boundary changed")
    if totals != Counter(
        rows=44082, complete27=41358, missing_weather=1374, missing_vegetation=1380, missing_both=30
    ):
        raise ValueError("Quoted dataset counts differ")
    if len(grids) != 822 or dict(by_year) != handoff["by_year"]:
        raise ValueError("Quoted year support differs")
    primary, overlap = read_csv(PRIMARY), read_csv(OVERLAP)
    for row in primary + overlap:
        exact = Fraction(2 * int(row["wins"]) + int(row["ties"]), 2 * int(row["pairs"]))
        if abs(float(exact) - float(row["auxiliary_pair_AUC"])) > 1e-14:
            raise ValueError("Recorded auxiliary-credit arithmetic differs")
    manifest = json.loads((folder / "authoring_manifest.json").read_text(encoding="utf8"))
    source_slices = [
        ("four_province", "all_same_grid_month"),
        ("four_province", "gap_1_to_3_days"),
        ("separate_Mersin", "all_same_grid_month"),
        ("separate_Mersin", "gap_1_to_3_days"),
    ]
    comparisons = 0
    for i, (cohort, subset) in enumerate(source_slices):
        for j, variant in enumerate(
            ["primary_weather_XGBoost", "broad_weather_XGBoost", "frozen_linear"], 1
        ):
            values = [
                float(r["auxiliary_pair_AUC"])
                for r in primary
                if (r["cohort"], r["slice"], r["variant"]) == (cohort, subset, variant)
            ]
            if len(values) != 9:
                raise ValueError("Nine scenarios required for each range")
            expected = f"{min(values):.6f} - {max(values):.6f}".replace(".", ",")
            if manifest["tables"]["results"]["rows"][i][j] != expected:
                raise ValueError("A quoted model-comparison range differs")
            comparisons += 1
    report = {
        "status": "passed_independent_csv_counts_target_boundary_and_pair_arithmetic",
        "dataset_counts": dict(totals),
        "grid_cells": len(grids),
        "by_year": dict(by_year),
        "pair_credit_rows_recalculated": len(primary) + len(overlap),
        "nine_scenario_ranges_recalculated": comparisons,
        "input_sha256": {str(p): sha(p) for p in [CSV, PRIMARY, OVERLAP, HANDOFF, DICTIONARY]},
        "no_new_fit_prediction_or_target_acceptance": True,
    }
    (folder / "evidence_readback.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("PASS independent_research_counts_and_675_credit_rows_12_ranges")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", type=Path, required=True)
    main(parser.parse_args().workdir.resolve())
