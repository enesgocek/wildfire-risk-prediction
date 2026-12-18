"""Reproduce the seven frozen NDMI stages in a new, isolated run directory."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
STAGES = {
    2: "persistence",
    3: "first_xgboost",
    4: "xgboost_600",
    5: "assessment_2023",
    6: "assistant_search",
    7: "candidate_confirmation",
}


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False, allow_nan=False)


def bind(folder, template, **paths):
    """Only rebind prior artifacts. Never alter the original protocol or thresholds."""
    config = read(template)
    for key, path in paths.items():
        if key not in config or key + "_sha256" not in config:
            raise ValueError(f"Unknown input {key}")
        config[key] = path.resolve().relative_to(folder.resolve()).as_posix()
        config[key + "_sha256"] = digest(path)
    target = folder / "configs" / template.name
    save(target, config)
    return target


def unpack_approved(archive, folder, spec):
    """The release pins the exact ZIP. Only five inputs and the data review are needed."""
    if digest(archive) != spec["archive_sha256"]:
        raise ValueError("Unrecognized training ZIP")
    dataset = Path(spec["dataset_path"])
    with ZipFile(archive) as source:
        for member, rel, expected in [
            (
                "izlenebilirlik/birlestirme_asamasi_manifest.json",
                dataset / "manifest.json",
                spec["dataset_manifest_sha256"],
            ),
            (
                "izlenebilirlik/bagimsiz_veriseti_denetimi.json",
                Path(spec["dataset_acceptance_path"]),
                spec["dataset_acceptance_sha256"],
            ),
        ]:
            dest = folder / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as target:
                target.write(source.read(member))
            if digest(dest) != expected:
                raise ValueError("Changed archive manifest or review")
        artifacts = read(folder / dataset / "manifest.json")["artifacts"]
        for name in INPUTS:
            dest = folder / dataset / name
            with source.open("veriler/" + name) as stream, dest.open("xb") as target:
                shutil.copyfileobj(stream, target)
            if digest(dest) != artifacts[name]["sha256"]:
                raise ValueError("Changed archive input: " + name)


INPUTS = ("columns.json", "learning.parquet", "tuning.parquet", "separate_assessment.parquet")


def prepare(folder, archive=None):
    release = ROOT / "configs/monthly_ndmi_release_v1.json"
    plan = ROOT / "configs/monthly_ndmi_assistant_training_v1.json"
    if digest(release) != read(plan)["immutable_release_sha256"]:
        raise ValueError("Release identity changed")
    spec = read(release)
    folder.mkdir(parents=True, exist_ok=False)
    if archive is not None:
        unpack_approved(archive, folder, spec)
    else:
        dataset = Path(spec["dataset_path"])
        manifest = dataset / "manifest.json"
        if not (ROOT / manifest).is_file():
            raise FileNotFoundError(
                "Accepted local dataset missing. Supply --archive <approved.zip>."
            )
        if digest(ROOT / manifest) != spec["dataset_manifest_sha256"]:
            raise ValueError("Manifest identity changed")
        artifacts = read(ROOT / manifest)["artifacts"]
        files = {manifest: spec["dataset_manifest_sha256"]}
        for kind in ("dataset_acceptance", "package_acceptance"):
            files[Path(spec[kind + "_path"])] = spec[kind + "_sha256"]
        for name in INPUTS:
            files[dataset / name] = artifacts[name]["sha256"]
        for relative, expected in files.items():
            dest = folder / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, dest)
            if digest(dest) != expected:
                raise ValueError(f"Changed training input: {relative.name}")
    for path in (release, plan, *sorted((ROOT / "scripts/training").glob("0[1-7]_*.py"))):
        dest = folder / path.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    shutil.copytree(
        ROOT / "src", folder / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
    )


def run_stage(folder, n):
    (script,) = (folder / "scripts/training").glob(f"{n:02}_*.py")
    flags = [] if n == 1 else ["--execute" if n >= 6 else "--run"]
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(folder / "src"), str(folder)]))
    subprocess.run(
        [sys.executable, "-B", str(script), *flags], cwd=folder, env=env, timeout=970, check=True
    )
    if n == 1:
        return None
    base = folder / "outputs/reports/experiments" / f"monthly_ndmi_{STAGES[n]}_v1"
    (result,) = base.glob("*/summary.json" if n == 6 else "*/result.json")
    if n == 6 and read(result)["status"] != "completed_bounded_comparison":
        raise ValueError("Incomplete model comparison")
    return result


def verify_winner(summary, frozen):
    selected = read(summary)["selected_2022_approach"]
    if selected != frozen["selected_candidate"]:
        raise ValueError("2022 winner changed, stop before candidate assessment")
    candidate = summary.parent / selected / "result.json"
    model = candidate.with_name("model.ubj")
    record = read(candidate)
    if (
        digest(model) != record["artifacts_sha256"]["model.ubj"]
        or digest(model) != frozen["model_sha256"]
        or record["tree_count"] != frozen["tree_count"]
    ):
        raise ValueError("Candidate differs from frozen model")
    return candidate, model


def replay(folder, archive=None):
    configs = ROOT / "configs"
    print("Replay:", folder, flush=True)
    prepare(folder, archive)
    run_stage(folder, 1)
    baseline = run_stage(folder, 2)
    bind(folder, configs / "monthly_ndmi_first_xgboost_v1.json", baseline_result=baseline)
    first = run_stage(folder, 3)
    rule = bind(
        folder,
        configs / "monthly_ndmi_xgboost_600_v1.json",
        baseline_result=baseline,
        previous_result=first,
    )
    control = run_stage(folder, 4)
    selection = configs / "monthly_ndmi_frozen_selection_v1.json"
    model = control.with_name("model.ubj")
    if digest(model) != read(selection)["model_sha256"]:
        raise ValueError("600-tree control differs from frozen model")
    bind(
        folder, selection, rule_plan=rule, selected_result=control, other_result=first, model=model
    )
    previous = run_stage(folder, 5)
    summary = run_stage(folder, 6)
    plan = configs / "monthly_ndmi_assistant_selection_v1.json"
    candidate, model = verify_winner(summary, read(plan))
    bind(
        folder,
        plan,
        search_summary=summary,
        model=model,
        candidate_result=candidate,
        previous_assessment=previous,
    )
    result = run_stage(folder, 7)
    save(
        folder / "receipt.json",
        {
            "completed_utc": datetime.now(UTC).isoformat(),
            "input": "approved_zip" if archive else "approved_local_files",
            "role": "replay_of_previously_assessed_2023_benchmark",
            "model_sha256": digest(model),
            "metrics": read(result)["metrics"],
            "artifacts": {
                p.relative_to(folder).as_posix(): digest(p)
                for p in (baseline, first, control, previous, summary, candidate, model, result)
            },
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.add_argument("--archive", type=Path, help="Exact approved monthly training ZIP")
    args = parser.parse_args()
    replay(ROOT / "outputs/replays" / uuid4().hex[:12], args.archive)
