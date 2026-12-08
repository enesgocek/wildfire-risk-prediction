"""Offline boundary-weight diagnostic for the completed four-cell sample."""

import json
import warnings
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import numpy as np

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "outputs/reports/dataset"
RUN = BASE / "landsat_manual_continuation_v2/20261208T122339Z_46c06292"
CAT = BASE / "landsat_spatial_compatibility_v1/20261207T170935Z_314a5a00/public_catalogs.json"


def main():
    assert (
        digest(RUN / "readback.json")
        == "37919e565b2ab0fc93d9130d65f552aa59bbf5a0b4a1d012a76e2bc2151fcafa"
    )
    upstream = json.loads((RUN / "readback.json").read_bytes())
    for name, sha in upstream["artifact_sha256"].items():
        assert digest(RUN / name) == sha
    plan = json.loads((RUN / "plan.json").read_bytes())
    assert digest(CAT) == plan["catalog_sha256"]
    catalog = json.loads(CAT.read_bytes())
    rows = []
    for row in json.loads((RUN / "summaries.json").read_bytes()):
        grid, days = row["grid_id"], row["window_days"]
        with np.load(RUN / grid / "weights.npz", allow_pickle=False) as z:
            exact = z["area_m2"]
        selected = [
            s
            for s in catalog[grid]
            if datetime.fromisoformat(s["datetime"])
            >= datetime(2022, 7, 1, tzinfo=UTC) - timedelta(days=days)
        ]
        stacks = {key: [] for key in ("ndvi", "ndmi")}
        for s in selected:
            with np.load(RUN / grid / (s["id"] + ".npz"), allow_pickle=False) as z:
                for key in stacks:
                    stacks[key].append(z[key])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = {key: np.nanmedian(np.stack(values), axis=0) for key, values in stacks.items()}
        valid = np.isfinite(med["ndvi"]) & np.isfinite(med["ndmi"])
        for label, weights in [
            ("exact", exact),
            ("round_255_hypothesis", np.rint(exact / 900 * 255) / 255 * 900),
            ("floor_255_hypothesis", np.floor(exact / 900 * 255) / 255 * 900),
        ]:
            result = dict(grid_id=grid, window_days=days, weight_hypothesis=label)
            for key, a in med.items():
                value = float(np.sum(a[valid] * weights[valid]) / weights[valid].sum())
                result[key + "_minus_exact"] = value - row["local_" + key]
                result[key + "_minus_old"] = value - row["old_" + key]
            rows.append(result)
    out = (
        BASE
        / "four_cell_weight_review_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    out.mkdir(parents=True)
    report = dict(
        status="offline_sensitivity_only_not_equivalence",
        run_sha256=digest(RUN / "readback.json"),
        producer_sha256=digest(Path(__file__)),
        rows=rows,
        network_requests=0,
        earth_engine_weight_implementation_verified=False,
    )
    (out / "readback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT).as_posix())
    print(json.dumps([r for r in rows if "C652" in r["grid_id"] and r["window_days"] == 60]))


if __name__ == "__main__":
    main()
