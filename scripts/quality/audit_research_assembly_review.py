"""Independent column-by-column assembly audit, without calling the join producer."""

import argparse
import json
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import pandas as pd

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.final_merge_gate import require_final_merge_approval

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
BUNDLE = BASE / "experimental_SU_inspection_v2/20261123T102954Z_6d6e52c1"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links += [v for k, v in attrs if k == "href"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assembly", type=Path, required=True)
    args = parser.parse_args()
    folder = args.assembly.resolve()
    if not folder.is_relative_to(BASE / "research_assembly_review_v1"):
        raise ValueError("Unexpected assembly root")
    receipt_path = folder / "readback.json"
    r = json.loads(receipt_path.read_bytes())
    for name, sha in r["input_sha256"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("Original input or producer changed")
    for name, sha in r["artifact_sha256"].items():
        if digest(folder / name) != sha:
            raise ValueError("Assembled artifact changed")
    parquet = pd.read_parquet(folder / "research_review.parquet")
    text = pd.read_csv(folder / "research_review.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(parquet, text, check_exact=True)
    column_checks = 0
    for name in ("features.csv", "provenance.csv", "inspection_memberships.csv"):
        source = pd.read_csv(BUNDLE / name, float_precision="round_trip")
        pd.testing.assert_frame_equal(parquet[source.columns], source, check_exact=True)
        column_checks += len(source.columns)
    keys = ["grid_id", "prediction_timestamp_utc"]
    if len(parquet) != 44082 or parquet.duplicated(keys).any():
        raise ValueError("Changed cohort key count")
    if not (
        parquet.target.isna().all()
        and parquet.accepted_L_membership.isna().all()
        and parquet.daily_observation_status.eq("unknown").all()
        and parquet.negative_label_permitted.eq(False).all()
    ):
        raise ValueError("Unexpected label or observation acceptance")
    review = json.loads((folder / "assembly_review.json").read_bytes())
    if set(review["parts"]) != {"weather", "landscape", "vegetation", "observation", "targets"}:
        raise ValueError("Missing part review")
    for part, value in review["parts"].items():
        if digest(folder / (part + "_review.json")) != value["manifest_sha256"]:
            raise ValueError("Part review identity changed")
    try:
        require_final_merge_approval(review, {})
    except PermissionError:
        pass
    else:
        raise ValueError("Final merge should remain blocked")
    schema = json.loads((folder / "schema.json").read_bytes())
    if len(schema["feature_columns"]) != 27 or set(schema["feature_columns"]) & set(
        schema["non_model_input_columns"]
    ):
        raise ValueError("Input/metadata separation failed")
    link_parser = Links()
    link_parser.feed((folder / "BASLA.html").read_text(encoding="utf-8"))
    for href in link_parser.links:
        parsed = urlsplit(href)
        if parsed.scheme == "file":
            target = Path(unquote(parsed.path).lstrip("/"))
        elif not parsed.scheme:
            target = folder / unquote(parsed.path)
        else:
            raise ValueError("Unexpected start-page link scheme")
        if not target.resolve().is_relative_to(ROOT) or not target.is_file():
            raise ValueError("Missing start-page target")
    out = (
        BASE
        / "research_assembly_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True, exist_ok=False)
    result = {
        "status": "all_source_columns_and_formats_match_final_labelled_merge_remains_blocked",
        "analysis_date": "2026-12-07",
        "assembly_receipt_sha256": digest(receipt_path),
        "auditor_sha256": digest(Path(__file__)),
        "rows": len(parquet),
        "columns": len(parquet.columns),
        "source_column_checks_including_repeated_keys": column_checks,
        "local_start_page_links_verified": len(link_parser.links),
        "real_browser_render_verified": False,
        "new_training_prediction_or_final_merge": False,
    }
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix(), flush=True)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
