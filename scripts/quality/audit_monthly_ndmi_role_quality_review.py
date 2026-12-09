"""Check selected temporal roles independently and reconcile primary profile counts."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
SOURCE = BASE / "monthly_ndmi_role_quality_review_v1/20261209T003608Z_7375875a"
PRIOR = BASE / "monthly_ndmi_environment_audit_v1/20261209T002425Z_1c0cb288/readback.json"


def main():
    if digest(SOURCE / "readback.json") != (
        "dd11b8846ce3222456459a7350cd2111f3c3c8a1e51a2987db00cb35559795d1"
    ):
        raise ValueError("Role/profile receipt changed")
    receipt = json.loads((SOURCE / "readback.json").read_text())
    for name, sha in receipt["artifacts"].items():
        if name not in {
            "date_roles.parquet",
            "quality_profile_date_counts.parquet",
            "quality_profile_role_summary.csv",
            "quality_profile_month_summary.csv",
        }:
            raise ValueError("Unknown role/profile artifact")
        if digest(SOURCE / name) != sha:
            raise ValueError("Role/profile artifact changed")
    dates = pd.read_parquet(SOURCE / "date_roles.parquet")
    counts = pd.read_parquet(SOURCE / "quality_profile_date_counts.parquet")
    issue, future = [
        pd.to_datetime(dates[name], utc=True) for name in ("issue_cutoff_utc", "future_cutoff_utc")
    ]
    expected = issue.dt.year.map(
        lambda year: (
            "learning" if year < 2022 else "tuning" if year == 2022 else "separate_assessment"
        )
    )
    boundaries = pd.to_datetime(
        expected.map(
            {"learning": "2022-01-01", "tuning": "2023-01-01", "separate_assessment": "2024-01-01"}
        ),
        utc=True,
    )
    if (
        len(dates) != 350
        or dates.issue_cutoff_utc.duplicated().any()
        or not issue.dt.year.between(2018, 2023).all()
        or not dates["role"].eq(expected).all()
        or not dates.target_within_role_boundary.eq(future.le(boundaries)).all()
        or not pd.to_datetime(dates.role_end_exclusive_utc, utc=True).eq(boundaries).all()
        or not dates["rows"].eq(2889).all()
    ):
        raise ValueError("Independent temporal role/boundary check failed")
    if counts.duplicated(["issue_cutoff_utc", "profile"]).any() or len(counts) != 1750:
        raise ValueError("Incomplete or repeated quality profile dates")
    linked = counts.merge(
        dates[["issue_cutoff_utc", "role", "target_within_role_boundary"]],
        on="issue_cutoff_utc",
        validate="many_to_one",
        suffixes=("", "_date"),
    )
    if (
        not linked["role"].eq(linked.role_date).all()
        or not linked.within_role.eq(linked.target_within_role_boundary).all()
        or linked.primary_profile_accepted.any()
        or not linked.candidate_cells.between(0, 2889).all()
        or not linked.above_one_flagged_candidate_cells.between(0, linked.candidate_cells).all()
    ):
        raise ValueError("Profile metadata or admission mismatch")
    pivot = counts.pivot(index="issue_cutoff_utc", columns="profile", values="candidate_cells")
    chain = [
        "positive_support_full_weather",
        "support_0p5_full_weather",
        "support_0p8_full_weather",
        "support_0p95_full_weather",
    ]
    if any(not pivot[a].ge(pivot[b]).all() for a, b in zip(chain, chain[1:], strict=False)):
        raise ValueError("Quality thresholds are not monotone")
    overshoot = (
        counts.loc[counts.profile.eq("support_0p8_full_weather")]
        .set_index("issue_cutoff_utc")
        .above_one_flagged_candidate_cells
    )
    pd.testing.assert_series_equal(
        pivot.support_0p8_full_weather - overshoot,
        pivot.support_0p8_no_overshoot_full_weather,
        check_names=False,
    )
    within = counts.loc[counts.within_role]
    totals = (
        within.groupby(["role", "profile"])[
            ["candidate_cells", "above_one_flagged_candidate_cells"]
        ]
        .sum()
        .sort_index()
    )
    saved = (
        pd.read_csv(SOURCE / "quality_profile_role_summary.csv")
        .set_index(["role", "profile"])
        .sort_index()
    )
    pd.testing.assert_frame_equal(totals, saved)
    if digest(PRIOR) != receipt["source_audit_receipt_sha256"]:
        raise ValueError("Prior independent full numeric audit changed")
    prior = json.loads(PRIOR.read_text())
    prior_roles = {"train": "learning", "validation": "tuning", "assessment": "separate_assessment"}
    for row in prior["new_target_temporal_split_proposal"]:
        role = prior_roles[row["role_proposal_only"]]
        actual = int(totals.loc[(role, "support_0p8_full_weather"), "candidate_cells"])
        if actual != row["unaccepted_0p8_full_weather_profile_cells"]:
            raise ValueError("New role counts differ from prior source-based independent audit")
    if int((~dates.target_within_role_boundary).sum()) != 8:
        raise ValueError("Boundary purge count changed")
    output = (
        BASE
        / "monthly_ndmi_role_quality_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "readback.json",
        {
            "status": "selected_roles_and_quality_counts_checked_primary_quality_pending",
            "producer_sha256": digest(Path(__file__)),
            "source_receipt_sha256": digest(SOURCE / "readback.json"),
            "prior_independent_numeric_audit_sha256": digest(PRIOR),
            "date_roles_checked": len(dates),
            "quality_date_counts_checked": len(counts),
            "role_profile_totals_checked": len(totals),
            "source_based_0p8_count_reconciliation_roles": 3,
            "primary_quality_profile_accepted": False,
            "new_model_training_scoring_or_final_merge": False,
            "2024_or_2025_scientific_values_opened": False,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("selected_roles_and_quality_counts_checked_primary_quality_pending", flush=True)


if __name__ == "__main__":
    main()
