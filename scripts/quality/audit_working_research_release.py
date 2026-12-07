"""Verify complete ZIP, unchanged source copies and relocation; no browser-render claim."""

import argparse
import json
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

from verify_local_research_release import verify

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
OLD = BASE / "portable_research_release_v1/20261124T190220Z_58fe285c/package"
DATA = BASE / "research_assembly_review_v1/20261207T171802Z_ddc70e99"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.targets.extend(v for k, v in attrs if k == "href")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, required=True)
    args = parser.parse_args()
    release = args.release.resolve()
    if not release.is_relative_to(BASE / "working_research_release_v1"):
        raise ValueError("Unexpected release root")
    verified = verify(release)
    package = release / "package"
    original_files = [p for p in OLD.rglob("*") if p.is_file()]
    for p in original_files:
        if digest(p) != digest(package / "historical" / p.relative_to(OLD)):
            raise ValueError("Historical scientific or interface source changed")
    data_receipt = json.loads((DATA / "readback.json").read_bytes())
    for name, sha in data_receipt["artifact_sha256"].items():
        if name != "BASLA.html" and digest(package / "working_dataset" / name) != sha:
            raise ValueError("Working dataset source changed")
    out = (
        BASE
        / "working_research_release_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    relocated = out / "relocated/package"
    relocated.mkdir(parents=True, exist_ok=False)
    with ZipFile(release / "research_release.zip") as archive:
        archive.extractall(relocated)  # Names, uniqueness and traversal checked by verify first.
    manifest = json.loads((package / "manifest.json").read_bytes())
    for name, entry in manifest["files"].items():
        if digest(relocated / name) != entry["sha256"]:
            raise ValueError("Relocated file mismatch")
    if digest(relocated / "manifest.json") != digest(package / "manifest.json"):
        raise ValueError("Relocated manifest mismatch")
    links = Links()
    links.feed((relocated / "index.html").read_text(encoding="utf-8"))
    for name in links.targets:
        target = (relocated / name).resolve()
        if ":" in name or not target.is_relative_to(relocated.resolve()) or not target.is_file():
            raise ValueError("Nonportable start-page link")
    receipt_path = release / "readback.json"
    source = json.loads(receipt_path.read_bytes())
    if not all(digest(ROOT / name) == sha for name, sha in source["input_sha256"].items()):
        raise ValueError("Source closure changed")
    result = {
        "status": "directory_ZIP_sources_and_relocation_verified_not_final_labelled_merge",
        "analysis_date": "2026-12-07",
        "release_receipt_sha256": digest(receipt_path),
        "auditor_sha256": digest(Path(__file__)),
        "files_including_manifest": verified["files_including_manifest"],
        "unchanged_historical_files": len(original_files),
        "relocated_root_links_verified": len(links.targets),
        "real_browser_render_verified": False,
        "new_model_training_prediction_or_label_acceptance": False,
    }
    (out / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix(), flush=True)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
