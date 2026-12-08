import io
import json
import sys
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.request import Request

from scripts.quality import run_ohsome_road_controls_diagnostic as driver


def test_instrumented_403_keeps_legacy_stop_and_adds_only_safe_sidecar(tmp_path, monkeypatch):
    secret = "unit-test-dummy-credential"
    downloads = tmp_path / "outputs/reports/dataset/ohsome_controls_download_v1"
    helper = tmp_path / "src/wildfire_risk_prediction/ohsome_error_diagnostics.py"
    helper.parent.mkdir(parents=True)
    helper.write_bytes(b"# diagnostic fixture\n")
    monkeypatch.setattr(driver, "ROOT", tmp_path)
    monkeypatch.setattr(driver, "DOWNLOADS", downloads)
    calls = []

    class Inner:
        def open(self, request, timeout):
            calls.append(1)
            body = json.dumps({"error": {"message": "Access disallowed"}, "echo": secret}).encode()
            raise HTTPError(request.full_url, 403, "Forbidden", {}, io.BytesIO(body))

    legacy = SimpleNamespace(build_opener=lambda *_: Inner())

    def run():
        output = downloads / "test_run"
        output.mkdir(parents=True)
        try:
            legacy.build_opener().open(
                Request("https://example.org", headers={"Authorization": secret}), timeout=30
            )
        except HTTPError:
            (output / "state.json").write_text(
                json.dumps({"status": "stopped_HTTP_403"}), encoding="utf-8"
            )

    legacy.main = run
    spec = SimpleNamespace(loader=SimpleNamespace(exec_module=lambda _: None))
    monkeypatch.setattr(driver.importlib.util, "spec_from_file_location", lambda *_: spec)
    monkeypatch.setattr(driver.importlib.util, "module_from_spec", lambda *_: legacy)
    monkeypatch.setattr(sys, "argv", ["driver", "--prompt-key"])
    driver.main()
    output = downloads / "test_run"
    diagnostic = next(output.glob("safe_error_diagnostic_*.json"))
    parsed = json.loads(diagnostic.read_text(encoding="utf-8"))
    assert calls == [1] and parsed["state_status"] == "stopped_HTTP_403"
    assert parsed["http_error_metadata"][0]["message_category_signals"] == ["access_disallowed"]
    assert parsed["error_body_or_authorization_or_key_stored"] is False
    assert secret not in diagnostic.read_text(encoding="utf-8")
    assert not list(output.glob("*.parquet"))
