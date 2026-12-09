"""Verify portable copies, all ZIP member bytes and exact predictor dictionary."""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from uuid import uuid4
from zipfile import ZipFile

import pyarrow.parquet as pq

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.public_road_archive import write_json

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", required=True, type=Path)
    args = parser.parse_args()
    folder = args.package.resolve()
    if folder.parent != (BASE / "monthly_ndmi_training_package_v1").resolve():
        raise ValueError("An actual monthly training package output is required")
    receipt = json.loads((folder / "readback.json").read_text())
    if receipt["status"] != "training_package_created_awaiting_independent_archive_audit":
        raise ValueError("Package preparation did not finish")
    if (
        digest(ROOT / "scripts/quality/build_monthly_ndmi_training_package.py")
        != receipt["producer_sha256"]
    ):
        raise ValueError("Package builder code changed")
    package = folder / "package"
    manifest_path = package / "paket_manifesti.json"
    if digest(manifest_path) != receipt["package_manifest_sha256"]:
        raise ValueError("Portable file ledger changed")
    manifest = json.loads(manifest_path.read_text())
    expected = dict(manifest["files"])
    expected["paket_manifesti.json"] = digest(manifest_path)
    actual = {p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}
    if actual != set(expected) or len(actual) != receipt["package_files"]:
        raise ValueError("Portable package member set differs")
    for name, sha in expected.items():
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name:
            raise ValueError("Nonportable or escaping member path")
        if digest(package / name) != sha:
            raise ValueError("A portable local member changed")
    for name, item in receipt["source_copies"].items():
        if digest(ROOT / item["source"]) != item["sha256"] or expected[name] != item["sha256"]:
            raise ValueError("A copied member differs from the accepted original")
    archive = folder / "aylik_bitki_ortusu_egitim_verisi_v1.zip"
    if digest(archive) != receipt["archive_sha256"]:
        raise ValueError("ZIP container changed")
    uncompressed = 0
    with ZipFile(archive) as zipped:
        names = zipped.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError("ZIP has missing, extra or duplicate members")
        for name in names:
            sha = hashlib.sha256()
            with zipped.open(name) as stream:
                for block in iter(lambda: stream.read(2 * 1024 * 1024), b""):
                    uncompressed += len(block)
                    sha.update(block)
            if sha.hexdigest() != expected[name]:
                raise ValueError("ZIP member bytes differ from accepted package content")
    columns = json.loads((package / "veriler/columns.json").read_text())
    dictionary = json.loads((package / "degisken_sozlugu.json").read_text())["columns"]
    schema = pq.ParquetFile(package / "veriler/cohort.parquet").schema_arrow.names
    if [row["column"] for row in dictionary] != schema:
        raise ValueError("Portable dictionary does not match all 40 columns")
    if [row["column"] for row in dictionary if row["use_as_primary_input"]] != columns["features"]:
        raise ValueError("Portable dictionary promotes metadata or changes predictors")
    if len(columns["features"]) != 28:
        raise ValueError("Predictor count differs")
    state = json.loads((package / "VERISETI_DURUMU.json").read_text())
    acceptance = json.loads(
        (package / "izlenebilirlik/bagimsiz_veriseti_denetimi.json").read_text()
    )
    acceptance_path = package / "izlenebilirlik/bagimsiz_veriseti_denetimi.json"
    if (
        digest(acceptance_path) != receipt["dataset_acceptance_sha256"]
        or not state["ready_for_user_manual_training"]
        or state["models_trained_or_scored"]
        or not acceptance["ready_for_user_manual_training"]
    ):
        raise ValueError("Portable acceptance identity or scope differs")
    counts = {}
    for role, expected_rows in acceptance["primary_counts_by_role"].items():
        counts[role] = pq.ParquetFile(package / "veriler" / (role + ".parquet")).metadata.num_rows
        if counts[role] != expected_rows:
            raise ValueError("Portable primary role count differs")
    output = (
        BASE
        / "monthly_ndmi_training_package_audit_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(
        output / "readback.json",
        {
            "status": "portable_manual_training_package_verified",
            "ready_for_user_manual_training": True,
            "producer_sha256": digest(Path(__file__)),
            "package_path": str(folder.relative_to(ROOT)),
            "package_receipt_sha256": digest(folder / "readback.json"),
            "archive_sha256": digest(archive),
            "archive_bytes": archive.stat().st_size,
            "all_package_and_zip_members_checked": len(expected),
            "zip_uncompressed_bytes_checked": uncompressed,
            "copied_source_files_checked": len(receipt["source_copies"]),
            "primary_counts_by_role": counts,
            "dictionary_columns": len(dictionary),
            "primary_features": len(columns["features"]),
            "dataset_value_parity_verified_by_separate_acceptance": True,
            "new_model_training_or_scoring": False,
            "2025_final_values_opened": False,
        },
    )
    print("Sonuc klasoru:", output.relative_to(ROOT), flush=True)
    print("portable_manual_training_package_verified", flush=True)


if __name__ == "__main__":
    main()
