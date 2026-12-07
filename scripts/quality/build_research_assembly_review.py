"""Fresh cohort checks and one inspection table; no final labelled training merge."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from wildfire_risk_prediction import research_assembly as assembly
from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.final_merge_gate import require_final_merge_approval, review_digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
BUNDLE = BASE / "experimental_SU_inspection_v2/20261123T102954Z_6d6e52c1"


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-chain", type=Path, required=True)
    args = parser.parse_args()
    chain_path = args.input_chain.resolve()
    assembly.require(
        chain_path.is_relative_to(BASE / "research_input_chain_refresh_v1"),
        "Named integrity review root",
    )
    chain = json.loads(chain_path.read_bytes())
    assembly.require(
        chain["status"] == "existing_cohort_input_hashes_refreshed_not_final_part_acceptance"
        and chain["analysis_date"] == "2026-12-07"
        and chain["files"] == 3670
        and chain["month_receipts"] == 60,
        "Fresh completed input-chain review required",
    )
    receipt_path = BUNDLE / "readback.json"
    assembly.require(
        digest(receipt_path) == "86270dea5d9d12a1764ead780dcfa79166bed60a0977bf712e3df497d84bc366",
        "Existing experimental cohort identity",
    )
    source = json.loads(receipt_path.read_bytes())
    pins = {
        receipt_path: digest(receipt_path),
        chain_path: digest(chain_path),
        Path(__file__): digest(Path(__file__)),
        Path(assembly.__file__): digest(Path(assembly.__file__)),
    }
    for name, expected in source["artifact_sha256"].items():
        assembly.require(digest(BUNDLE / name) == expected, "Source package changed")
        pins[BUNDLE / name] = expected
    chain_files = chain_path.parent / "verified_inputs.json"
    assembly.require(
        digest(chain_files) == chain["verified_inputs_sha256"], "Dependency inventory identity"
    )
    pins[chain_files] = chain["verified_inputs_sha256"]
    x, q, m = [
        pd.read_csv(BUNDLE / name, float_precision="round_trip")
        for name in ("features.csv", "provenance.csv", "inspection_memberships.csv")
    ]
    combined = assembly.assemble_inspection(x, q, m)
    dictionary = json.loads((BUNDLE / "feature_dictionary.json").read_bytes())
    families = {
        "weather": [r["name"] for r in dictionary if r["family"] == "weather"],
        "landscape": [r["name"] for r in dictionary if r["family"] in ("landcover", "terrain")],
        "vegetation": [r["name"] for r in dictionary if r["family"] == "vegetation"],
    }
    assembly.require([len(families[k]) for k in families] == [11, 12, 4], "Feature family schema")
    scenario_fields = sorted(c for c in m if c.startswith("S_candidate_context_"))
    assembly.require(len(scenario_fields) == 9, "All existing scenario flags retained")
    out = (
        BASE
        / "research_assembly_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    print(out.relative_to(ROOT).as_posix(), flush=True)
    parts = {}
    for part, fields in families.items():
        values = x[fields]
        report = {
            "part": part,
            "status": "technical_checks_passed_for_existing_cohort",
            "scope": "44082_source_conditioned_keys_2018_2022_only",
            "rows": len(x),
            "feature_columns": fields,
            "rows_with_missing": int(values.isna().any(axis=1).sum()),
            "missing_by_column": {c: int(values[c].isna().sum()) for c in fields},
            "feature_table_sha256": digest(BUNDLE / "features.csv"),
            "provenance_table_sha256": digest(BUNDLE / "provenance.csv"),
            "full_final_2018_2023_part_acceptance": False,
            "historical_publication_availability_verified": False,
        }
        if part == "landscape":
            assembly.require(
                (x.groupby("grid_id")[fields].nunique(dropna=False) <= 1).all().all(),
                "Static feature changed within a cell",
            )
            report["static_values_constant_per_cell"] = True
        if part == "weather":
            report["primary_weather_eligible_rows"] = int(q.weather_primary_eligible.sum())
        save(out / (part + "_review.json"), report)
        parts[part] = {
            "status": report["status"],
            "manifest_sha256": digest(out / (part + "_review.json")),
        }
    for part, report in {
        "observation": {
            "status": "unknown_retained_scientific_acceptance_open",
            "unknown_rows": int(m.daily_observation_status.eq("unknown").sum()),
            "negative_label_permission_rows": int(m.negative_label_permitted.sum()),
        },
        "targets": {
            "status": "proposals_only_true_labels_unassigned",
            "true_target_present_rows": int(m.target.notna().sum()),
            "accepted_L_present_rows": int(m.accepted_L_membership.notna().sum()),
            "scenario_proposal_counts": {c: int(m[c].sum()) for c in scenario_fields},
        },
    }.items():
        report.update(
            {
                "part": part,
                "rows": len(m),
                "memberships_table_sha256": digest(BUNDLE / "inspection_memberships.csv"),
            }
        )
        save(out / (part + "_review.json"), report)
        parts[part] = {
            "status": report["status"],
            "manifest_sha256": digest(out / (part + "_review.json")),
        }
    review = {
        "status": "blocked_for_final_labelled_training_merge",
        "scientific_protocol_status": "not_accepted",
        "split": "research_cohort_2018_2022",
        "final_test_accessed": False,
        "parts": parts,
        "scope_is_full_2018_2023_training_review": False,
    }
    try:
        require_final_merge_approval(review, {})
    except PermissionError:
        guard_closed = True
    else:
        raise ValueError("Final labelled merge protection unexpectedly opened")
    save(out / "assembly_review.json", review)
    combined.to_parquet(out / "research_review.parquet", index=False, compression="zstd")
    combined.to_csv(out / "research_review.csv", index=False)
    save(
        out / "schema.json",
        {
            "keys": assembly.KEYS,
            "feature_columns": x.columns[2:].tolist(),
            "non_model_input_columns": [c for c in combined if c not in x.columns[2:]],
            "columns": [{"name": c, "dtype": str(combined[c].dtype)} for c in combined],
            "inspection_only_not_direct_training_input": True,
            "feature_dictionary": dictionary,
            "scenario_columns": scenario_fields,
            "S_is_true_positive_and_U_is_negative": False,
        },
    )
    (out / "README.txt").write_text(
        "BİRLEŞİK ARAŞTIRMA İNCELEME TABLOSU — 7 Aralık 2026\n\n"
        "research_review.parquet: tam hassasiyet ve sütun türleri için tercih edilir.\n"
        "research_review.csv: aynı kayıtların düz metin karşılığıdır.\n"
        "44.082 kaynak koşullu hücre-gün, 2018–2022; tam nüfus paneli değildir.\n"
        "27 özellik + kaynak/kalite bilgileri + dokuz ayrı S önerisi aynı anahtarda.\n"
        "S aday önerisidir; U yangın yokluğu değildir. target ve accepted_L boş.\n"
        "Gözlem unknown, negatif etiket izni false; eksikler doldurulmadı.\n"
        "Metadata, S bayrakları ve QA doğrudan model girdisi yapılmamalı.\n"
        "Anahtar/özellik listesini schema.json belirler. Yeni model eğitimi yok.\n"
        "Bu tablo inceleme içindir; nihai 0/1 etiketli eğitim birleşimi değildir.\n"
        "Beş ayrı parça kontrolü ve açık bilimsel konular assembly_review.json içinde.\n"
        "2023–2025 bilimsel değerleri veya yeni uydu hesapları bu tabloya eklenmedi.\n",
        encoding="utf-8",
    )
    old_screen = (BUNDLE / "inceleme.html").resolve().as_uri()
    (out / "BASLA.html").write_text(
        "<!doctype html><html lang='tr'><meta charset='utf-8'>"
        "<title>Araştırma verisi — 7 Aralık</title>"
        "<style>body{font:18px system-ui;max-width:900px;margin:50px auto;padding:24px;"
        "background:#f5f7fa;color:#172c41}li{margin:18px 0}a{color:#175c91}</style>"
        "<h1>Birleşik araştırma inceleme tablosu</h1>"
        f"<p><b>{len(combined):,} hücre–gün · 27 özellik · 9 adaylık ayarı</b></p>"
        "<p>2018–2022, dört ilde kaynak koşullu örneklem. Özellikler, kaynak zamanı, "
        "kalite ve adaylık bilgileri aynı anahtarda toplandı.</p>"
        "<ul><li><a href='research_review.csv'>Birleşik tablo — CSV</a></li>"
        "<li><a href='research_review.parquet'>Tam hassasiyetli tablo — Parquet</a></li>"
        f"<li><a href='{old_screen}'>44.082 satırlık mevcut filtreli inceleme ekranı</a></li>"
        "<li><a href='README.txt'>Nasıl okunmalı?</a></li>"
        "<li><a href='assembly_review.json'>Beş parça kontrolünün durumu</a></li></ul>"
        "<p><b>Bilimsel sınır:</b> S aday önerisi; U yangın yokluğu değildir. "
        "Gerçek yangın etiketi ve kabul edilmiş L boş, gözlem unknown kalır. "
        "Bu, doğrulanmış 0/1 etiketli nihai eğitim veri seti değildir.</p>"
        "<p>Önceki ekranın verisi değiştirilmedi. Bu başlangıç sayfasındaki eski ekran "
        "bağlantısı bu bilgisayardaki proje konumuna bağlıdır.</p></html>",
        encoding="utf-8",
    )
    # Lossless Parquet readback; CSV numeric text uses the existing round-trip parser.
    pd.testing.assert_frame_equal(
        pd.read_parquet(out / "research_review.parquet"), combined, check_exact=True
    )
    csv_back = pd.read_csv(out / "research_review.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(
        csv_back[assembly.KEYS], combined[assembly.KEYS], check_exact=True
    )
    np.testing.assert_array_equal(csv_back[x.columns[2:]].to_numpy(), x.iloc[:, 2:].to_numpy())
    assembly.require(all(digest(p) == h for p, h in pins.items()), "Source closure")
    result = {
        "status": "unified_experimental_inspection_table_ready_final_labelled_merge_blocked",
        "analysis_date": "2026-12-07",
        "rows": len(combined),
        "columns": len(combined.columns),
        "feature_count": 27,
        "grid_cells": int(x.grid_id.nunique()),
        "complete_feature_rows": int(x.iloc[:, 2:].notna().all(axis=1).sum()),
        "scenario_count": 9,
        "final_merge_guard_closed": guard_closed,
        "final_labelled_merge_or_new_training": False,
        "review_canonical_sha256": review_digest(review),
        "input_sha256": {p.relative_to(ROOT).as_posix(): h for p, h in pins.items()},
        "artifact_sha256": {p.name: digest(p) for p in out.iterdir() if p.is_file()},
    }
    save(out / "readback.json", result)
    print(
        json.dumps(
            {k: v for k, v in result.items() if k not in ("input_sha256", "artifact_sha256")}
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
