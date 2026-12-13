"""Check one real calendar per control point without authorizing unverified bands."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from time import monotonic
from uuid import uuid4

from scripts.quality.audit_atlas_effis_week import POINTS, ZONE
from scripts.web.serve_forest_planner import ROOT, build_planner
from wildfire_risk_prediction.atlas_fire_weather import CATALOG, AtlasFireWeather, read_response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", required=True)
    parser.parse_args()
    planner, _ = build_planner(recorded_evidence=False)
    start = datetime.now(UTC)
    day = start.astimezone(ZONE).date().isoformat()
    out = (
        ROOT
        / "outputs/reports/dataset/atlas_live_calendar_v1"
        / (start.strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    print(out.relative_to(ROOT), flush=True)
    transfers, results = [], {}

    def read(url, allowed, cap):
        body = read_response(url, allowed, cap)
        sha = hashlib.sha256(body).hexdigest()
        (out / (sha + (".xml" if url == CATALOG else ".html"))).write_bytes(body)
        transfers.append({"request": url, "sha256": sha, "bytes": len(body)})
        return body

    service = AtlasFireWeather(read=read)
    try:
        for name, (lon, lat) in POINTS.items():
            t0 = monotonic()
            plan = service.plan(planner.locations, lon, lat, day, 7)
            assert len(plan["days"]) == 7
            assert all(d["danger_class"] is None for d in plan["days"])
            assert plan["period_summary"]["peak_class"] is None
            counts = Counter(row["source"]["lookup"] for row in plan["days"])
            print(name, dict(counts), flush=True)
            results[name] = {"plan": plan, "seconds": round(monotonic() - t0, 3)}
            if not counts["time_unverified"]:
                break
    finally:
        service.close()
    report = {
        "started_utc": start.isoformat(),
        "results": results,
        "transfers": transfers,
        "attempts_point": len(service.attempts),
        "production_admission": False,
        "last_listed": max(service.catalog[1]) if service.catalog and service.catalog[1] else None,
        "total_body_bytes": sum(item["bytes"] for item in transfers),
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report["last_listed"], report["total_body_bytes"])


if __name__ == "__main__":
    main()
