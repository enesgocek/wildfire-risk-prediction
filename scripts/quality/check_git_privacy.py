"""Check working candidates or exact staged blobs without displaying secret values."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
MAX_BYTES = 2 * 1024 * 1024
# Exact path and reviewed bytes only. A regenerated image requires a new review.
REVIEWED_ASSETS = {
    "web/forest-planner/atlas.webp": (
        "0478e8e43cc713656427e2174be9f56ce5293214a592d7d2355a85e5854e7cbc"
    ),
    "docs/assets/atlas/atlas-desktop.jpg": (
        "1e2516910890cf99ae02da1507488ef106f00e1c61ce3df75206ce5ffdf76a56"
    ),
    "docs/assets/atlas/atlas-mobile.jpg": (
        "6d565068131c350f583edb62516f0689fa73f65e33d62bbee8e561a53dd732db"
    ),
}
RULES = {
    "private_key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "github_token": re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "google_access_token": re.compile(rb"\bya29\.[A-Za-z0-9_-]{20,}"),
    "google_client_secret": re.compile(rb"\bGOCSPX-[A-Za-z0-9_-]{20,}"),
    "google_api_key": re.compile(rb"\bAIza[A-Za-z0-9_-]{35}\b"),
    "aws_access_key": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "jwt": re.compile(rb"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{15,}\b"),
    "credential_json": re.compile(
        rb'"(?:refresh_token|client_secret|private_key)"\s*:\s*"[^"\r\n]{20,}"'
    ),
    "url_credentials": re.compile(rb"https?://[^\s/@:]{3,}:[^\s/@]{8,}@"),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL)


def paths(raw):
    return [value.decode("utf-8") for value in raw.split(b"\0") if value]


def findings(name, content):
    """Return only path/rule/line metadata, never the matched credential."""
    path = PurePosixPath(name)
    lower = name.lower()
    basename = path.name.lower()
    result = []
    if (
        lower.startswith(("outputs/", "data/raw/", "data/interim/", "data/processed/", "models/"))
        or any(
            p.lower() in {".agents", ".aws", ".codex", ".venv", "node_modules"} for p in path.parts
        )
        or (basename.startswith(".env") and basename != ".env.example")
        or basename in {"drive_connection.json", "credentials.json", "token.json", ".netrc"}
        or (basename.startswith("client_secret") and path.suffix.lower() == ".json")
        or path.suffix.lower()
        in {
            ".zip",
            ".docx",
            ".pdf",
            ".pem",
            ".key",
            ".p12",
            ".pfx",
            ".tif",
            ".tiff",
            ".hdf",
            ".h5",
            ".nc",
            ".parquet",
            ".pkl",
            ".joblib",
            ".ubj",
            ".onnx",
            ".npy",
            ".npz",
            ".xgb",
            ".safetensors",
            ".ckpt",
            ".pt",
            ".pth",
            ".sqlite",
            ".db",
        }
    ):
        result.append({"path": name, "rule": "private_or_bulk_path"})
    # The public FAO GAUL study boundary predates the size cap. No other bytes qualify.
    reviewed_boundary = (
        name == "data/aoi/aoi.geojson"
        and hashlib.sha256(content).hexdigest()
        == "d727a6c1e320650a47fd18c7077af847a82d4c99cdc87e49a3c32cb144ea7c22"
    )
    if len(content) > MAX_BYTES and not reviewed_boundary:
        result.append({"path": name, "rule": "oversized_blob"})
    if b"\0" in content and hashlib.sha256(content).hexdigest() != REVIEWED_ASSETS.get(name):
        result.append({"path": name, "rule": "binary_blob_requires_review"})
    for rule, pattern in RULES.items():
        for match in pattern.finditer(content):
            result.append(
                {"path": name, "rule": rule, "line": content[: match.start()].count(b"\n") + 1}
            )
    return result


def scan(scope):
    if scope == "tracked":
        names = paths(git("ls-files", "-z"))
        blobs = [(name, (ROOT / name).read_bytes()) for name in names]
    elif scope == "staged":
        names = paths(git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"))
        blobs = [(name, git("show", f":{name}")) for name in names]
    else:
        names = sorted(
            set(
                paths(git("diff", "HEAD", "--name-only", "--diff-filter=ACMR", "-z"))
                + paths(git("ls-files", "--others", "--exclude-standard", "-z"))
            )
        )
        blobs = [(name, (ROOT / name).read_bytes()) for name in names]
    matches = [finding for name, blob in blobs for finding in findings(name, blob)]
    report = {
        "status": "passed" if not matches else "blocked",
        "scope": scope,
        "files_checked": len(blobs),
        "bytes_checked": sum(len(blob) for _, blob in blobs),
        "findings": matches,
        "limits": (
            "Pattern/path checks plus human diff review; "
            "not proof that every possible secret is absent"
        ),
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=["working", "staged", "tracked"], default="staged")
    args = parser.parse_args()
    report = scan(args.scope)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["status"] == "passed" else 1)


if __name__ == "__main__":
    main()
