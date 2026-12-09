"""Turn the 13 frozen access responses into an offline, non-production calendar preview."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest
from wildfire_risk_prediction.fire_danger_presentation import danger_presentation
from wildfire_risk_prediction.fire_weather_service import parse_indices

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / ("outputs/reports/dataset/fire_weather_calendar_probe_v1/20261209T142505Z_e1d7cbe5")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    if not parser.parse_args().run:
        print("No access. --run reads existing responses only; no live requests or website.")
        return
    report = BASE / "readback.json"
    assert digest(report) == "c95807e88a2394e99fa59e12fcbe151e30c36c4a3f0a8458e6d2ac73b214df58"
    source = json.loads(report.read_text(encoding="utf-8"))
    rows = []
    assert len(source["records"]) == 13
    for row in source["records"]:
        raw = BASE / row["response_file"]
        assert digest(raw) == row["response_sha256"]
        if row["negative_control"]:
            try:
                parse_indices(raw.read_text(encoding="utf-8"))
            except ValueError:
                indices = None
            else:
                raise AssertionError("negative control unexpectedly contains indices")
        else:
            indices = parse_indices(raw.read_text(encoding="utf-8"))
            assert indices == row["indices"]
        rows.append(
            {
                "sample": row["sample"],
                "longitude": row["longitude"],
                "latitude": row["latitude"],
                "provider_valid_day": row["valid_day"],
                "provider_timezone": None,
                "provider_run_initialization_utc": None,
                "provider_publication_time_utc": None,
                "retrieved_at_utc": row["retrieved_at_utc"],
                "source_indices_for_research_only": indices,
                "display": danger_presentation(
                    indices["fwi"] if indices else None,
                    source_state="freshness_unknown" if indices else "unavailable",
                ),
                "response_sha256": row["response_sha256"],
            }
        )
    assert all(row["display"]["display_tone"] == "neutral_gray" for row in rows)
    output = (
        ROOT
        / "outputs/reports/dataset/fire_danger_calendar_preview_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    (output / "calendar_preview.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    receipt = {
        "status": "offline_calendar_shape_checked_unknown_freshness_kept_gray",
        "rows": len(rows),
        "numeric_but_freshness_unknown": sum(
            r["display"]["state"] == "freshness_unknown" for r in rows
        ),
        "unavailable": sum(r["display"]["state"] == "unavailable" for r in rows),
        "displayed_danger_classes": 0,
        "all_six_class_rules_prepared": True,
        "producer_sha256": digest(Path(__file__)),
        "input_hashes": {
            p.relative_to(ROOT).as_posix(): digest(p)
            for p in (
                report,
                ROOT / "configs/fire_danger_presentation_v1.json",
                ROOT / "src/wildfire_risk_prediction/fire_danger_presentation.py",
                ROOT / "src/wildfire_risk_prediction/fire_weather_service.py",
            )
        },
        "calendar_sha256": digest(output / "calendar_preview.json"),
        "production_admission": False,
        "live_requests": 0,
        "monthly_NDMI_used_for_class": False,
    }
    (output / "readback.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(output.relative_to(ROOT))
    print("13 offline rows: 12 numeric/freshness unknown, 1 unavailable; all neutral gray.")


if __name__ == "__main__":
    main()
