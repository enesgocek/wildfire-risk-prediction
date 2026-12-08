"""Capture four pinned, public implementation files; no key or data extraction request."""

import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import urlopen
from uuid import uuid4

from wildfire_risk_prediction.core_transfer import digest

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "4c1d04370340b028046acd03b15e942893929f7c"
FILES = [
    "src/ohsome_api/parquet.py",
    "src/ohsome_api/service/extraction/streaming.py",
    "src/ohsome_api/service/extraction/features.py",
    "src/ohsome_api/routers/extraction/features.py",
]


def main():
    output = (
        ROOT
        / "outputs/reports/dataset/ohsome_public_implementation_v1"
        / (datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    )
    output.mkdir(parents=True, exist_ok=False)
    records = []
    for name in FILES:
        url = f"https://raw.githubusercontent.com/GIScience/ohsome-api/{COMMIT}/{name}"
        with urlopen(url, timeout=20) as response:
            raw = response.read(65537)
        if len(raw) > 65536:
            raise ValueError("Public code size bound exceeded")
        destination = output / name.replace("/", "__")
        destination.write_bytes(raw)
        records.append(
            {
                "source": url,
                "file": destination.name,
                "bytes": len(raw),
                "sha256": digest(destination),
            }
        )
    result = {
        "repository_commit": COMMIT,
        "producer_sha256": digest(Path(__file__)),
        "created_at_utc": datetime.now(UTC).isoformat(),
        "files": records,
        "code_executed": False,
        "private_key_or_extraction_request": False,
        "deployed_version_identity_proven": False,
    }
    (output / "readback.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Kaynak kodu klasoru:", output.relative_to(ROOT))


if __name__ == "__main__":
    main()
