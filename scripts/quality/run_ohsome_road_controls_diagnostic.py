"""Instrument the frozen runner's HTTP error path without changing its request plan."""

import importlib.util
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.ohsome_error_diagnostics import safe_error_metadata

ROOT = Path(__file__).resolve().parents[2]
LEGACY_PATH = ROOT / "scripts/quality/run_ohsome_road_controls.py"
DOWNLOADS = ROOT / "outputs/reports/dataset/ohsome_controls_download_v1"


def main():
    spec = importlib.util.spec_from_file_location("_ohsome_frozen_controls_v1", LEGACY_PATH)
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    if "--plan-only" in sys.argv:
        legacy.main()
        return
    before = {p.resolve() for p in DOWNLOADS.glob("*") if p.is_dir()}
    resume = None
    if "--resume" in sys.argv:
        resume = Path(sys.argv[sys.argv.index("--resume") + 1]).resolve()
        resume.relative_to(DOWNLOADS)
    diagnostics = []
    real_build_opener = legacy.build_opener

    class DiagnosticOpener:
        def __init__(self, *handlers):
            self.inner = real_build_opener(*handlers)

        def open(self, request, timeout):
            try:
                return self.inner.open(request, timeout=timeout)
            except HTTPError as error:
                diagnostics.append(safe_error_metadata(error))
                raise

    legacy.build_opener = DiagnosticOpener
    try:
        legacy.main()
    finally:
        legacy.build_opener = real_build_opener
    after = {p.resolve() for p in DOWNLOADS.glob("*") if p.is_dir()}
    new = after - before
    output = resume if resume is not None else next(iter(new)) if len(new) == 1 else None
    if output is None or not (output / "state.json").is_file():
        return
    state = json.loads((output / "state.json").read_text(encoding="utf-8"))
    sidecar = {
        "version": "ohsome_safe_error_diagnostic_v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "driver_sha256": digest(Path(__file__)),
        "legacy_runner_sha256": digest(LEGACY_PATH),
        "diagnostic_helper_sha256": digest(
            ROOT / "src/wildfire_risk_prediction/ohsome_error_diagnostics.py"
        ),
        "state_sha256": digest(output / "state.json"),
        "state_status": state["status"],
        "http_error_metadata": diagnostics,
        "original_plan_request_and_byte_budgets_unchanged": True,
        "error_body_or_authorization_or_key_stored": False,
    }
    name = "safe_error_diagnostic_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ") + ".json"
    with (output / name).open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(sidecar, indent=2) + "\n")
    print("Guvenli hata sinifi:", json.dumps(diagnostics))


if __name__ == "__main__":
    main()
