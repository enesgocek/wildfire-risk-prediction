"""Check stored search/confirmation results and produce scientific summary figures."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
SEARCH = (
    ROOT / "outputs/reports/experiments/monthly_ndmi_assistant_search_v1/20261209T144120Z_435d1954"
)
CONFIRMATION = (
    ROOT
    / "outputs/reports/experiments/monthly_ndmi_candidate_confirmation_v1/20261209T145343Z_c22cba47"
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    search = read(SEARCH / "summary.json")
    result = read(CONFIRMATION / "result.json")
    selection_path = ROOT / "configs/monthly_ndmi_assistant_selection_v1.json"
    selection = read(selection_path)
    if digest(selection_path) != result["source_hashes"]["selection"]:
        raise ValueError("Confirmation selection changed")
    if digest(SEARCH / "summary.json") != selection["search_summary_sha256"]:
        raise ValueError("Search ledger changed")
    if digest(ROOT / selection["model"]) != result["model_sha256"]:
        raise ValueError("Selected model changed")
    for name, expected in result["artifact_sha256"].items():
        if digest(CONFIRMATION / name) != expected:
            raise ValueError("Confirmation artifact changed")
    dataset = ROOT / read(ROOT / "configs/monthly_ndmi_release_v1.json")["dataset_path"]
    path = dataset / "separate_assessment.parquet"
    if digest(path) != result["input_sha256"]:
        raise ValueError("Assessment inputs changed")
    original = pd.read_parquet(
        path, columns=["grid_id", "issue_cutoff_utc", "target_future_30d_ndmi"]
    )
    predicted = pd.read_parquet(CONFIRMATION / "predictions.parquet")
    pd.testing.assert_frame_equal(
        predicted[["grid_id", "issue_cutoff_utc"]], original[["grid_id", "issue_cutoff_utc"]]
    )
    np.testing.assert_array_equal(predicted.actual_future_ndmi, original.target_future_30d_ndmi)
    errors = predicted.candidate_ndmi.to_numpy() - predicted.actual_future_ndmi.to_numpy()
    np.testing.assert_allclose(
        [np.abs(errors).mean(), np.sqrt((errors**2).mean())],
        [result["metrics"]["model"]["mae"], result["metrics"]["model"]["rmse"]],
        rtol=1e-12,
    )
    monthly = pd.read_csv(CONFIRMATION / "by_month.csv")
    if monthly.rows.sum() != len(predicted) or not (monthly.model_mae < monthly.baseline_mae).all():
        raise ValueError("Monthly assessment count/ordering changed")
    best = next(r for r in search["runs"] if r["name"] == search["best_new_candidate"])
    output = (
        ROOT
        / "outputs/reports/experiments/monthly_ndmi_optimization_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    charts = [
        (
            "2022: model seçimi",
            ["Sabit geçmiş", "İlk model", "Yeni aday"],
            [
                search["references"]["persistence"]["mae"],
                search["existing_600_control"]["metrics"]["mae"],
                best["metrics"]["mae"],
            ],
        ),
        (
            "2023: görülmüş benchmark karşılaştırması",
            ["Sabit geçmiş", "İlk model", "Yeni aday"],
            [
                result["metrics"]["baseline"]["mae"],
                result["previous_600_metrics"]["mae"],
                result["metrics"]["model"]["mae"],
            ],
        ),
    ]
    for axis, (title, labels, values) in zip(axes, charts, strict=True):
        bars = axis.bar(labels, values, color=["#9ca3af", "#6b95c4", "#147d64"], width=0.6)
        axis.set(title=title, ylabel="MAE (NDMI birimi) — düşük daha iyi", ylim=(0, 0.032))
        axis.bar_label(bars, labels=[f"{v:.5f}" for v in values], padding=4)
        axis.grid(axis="y", alpha=0.15)
        axis.set_axisbelow(True)
    fig.suptitle("Aylık NDMI tahmini: aynı yıl içindeki aynı örneklerde hata karşılaştırması")
    fig.savefig(output / "comparison.png", dpi=160)
    plt.close(fig)
    fig, axis = plt.subplots(figsize=(10, 4.3), layout="constrained")
    previous = read(ROOT / selection["previous_assessment"])
    x = list(range(len(monthly)))
    axis.plot(x, monthly.baseline_mae, marker="o", label="Sabit geçmiş referansı", color="#8e99a5")
    axis.plot(
        x,
        [m["model_mae"] for m in previous["by_month"]],
        marker="o",
        label="İlk 600 ağaçlı model",
        color="#6b95c4",
    )
    axis.plot(x, monthly.model_mae, marker="o", label="Seçilen yeni aday", color="#147d64")
    axis.set(
        xticks=x,
        xticklabels=[s[5:] for s in monthly.issue_month_utc],
        ylim=(0, 0.052),
        xlabel="2023 kesim ayı (Aralık kesimi yok)",
        ylabel="MAE (NDMI birimi)",
        title="Daha önce görülmüş 2023 benchmark'ında aylık hata",
    )
    axis.grid(alpha=0.2)
    axis.legend(frameon=False)
    fig.savefig(output / "monthly_2023.png", dpi=160)
    plt.close(fig)
    write_json(
        output / "readback.json",
        {
            "status": "passed_candidate_key_target_metric_readback_and_figures",
            "search_summary_sha256": digest(SEARCH / "summary.json"),
            "confirmation_result_sha256": digest(CONFIRMATION / "result.json"),
            "producer_sha256": digest(Path(__file__)),
            "model_fit_or_predict_performed": False,
            "stored_confirmation_errors_recomputed": True,
            "2025_values_opened": False,
            "artifact_sha256": {
                n: digest(output / n) for n in ("comparison.png", "monthly_2023.png")
            },
        },
    )
    print(output.relative_to(ROOT))
    print("model_fit_or_predict_performed=false; stored-result readback and figures completed")


if __name__ == "__main__":
    main()
