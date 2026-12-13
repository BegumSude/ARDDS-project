#!/usr/bin/env python3
"""Download HPO release files into data/ and record versions + SHA-256 in data/VERSIONS.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_RELEASE = "v2026-09-01"
BASE_URL_TEMPLATE = (
    "https://github.com/obophenotype/human-phenotype-ontology/releases/download/{release}/{filename}"
)
RELEASES_API_URL = (
    "https://api.github.com/repos/obophenotype/human-phenotype-ontology/releases?per_page=20"
)
FILES = ("hp.obo", "phenotype.hpoa", "genes_to_disease.txt")
VERSION_PREFIXES = ("data-version:", "#date:", "#version:")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_version_line(path: Path, max_lines: int = 50) -> str | None:
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for _ in range(max_lines):
            line = f.readline()
            if not line:
                break
            stripped = line.strip()
            lower = stripped.lower()
            for prefix in VERSION_PREFIXES:
                if lower.startswith(prefix):
                    return stripped
    return None


def download_url(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "ARDDS-setup-data/0.0.1"})
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                shutil.copyfileobj(resp, tmp)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise
    tmp_path.replace(dest)


def find_fallback_url(filename: str) -> tuple[str, str]:
    req = urllib.request.Request(
        RELEASES_API_URL, headers={"User-Agent": "ARDDS-setup-data/0.0.1"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        releases = json.loads(resp.read().decode("utf-8"))
    for rel in releases:
        tag = rel.get("tag_name")
        for asset in rel.get("assets", []):
            if asset.get("name") == filename and asset.get("browser_download_url"):
                return tag, asset["browser_download_url"]
    raise RuntimeError(f"Could not find {filename} in recent HPO releases.")


def load_versions(versions_path: Path) -> dict:
    if versions_path.exists():
        with versions_path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return {"release": DEFAULT_RELEASE, "files": {}}


def save_versions(versions_path: Path, data: dict) -> None:
    versions_path.parent.mkdir(parents=True, exist_ok=True)
    with versions_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")


def setup_data(data_dir: Path, release: str = DEFAULT_RELEASE) -> dict:
    data_dir.mkdir(parents=True, exist_ok=True)
    versions_path = data_dir / "VERSIONS.json"
    versions = load_versions(versions_path)
    versions["release"] = release
    files_meta = versions.setdefault("files", {})

    for filename in FILES:
        target = data_dir / filename
        recorded = files_meta.get(filename)
        if target.exists() and recorded and recorded.get("sha256"):
            actual_hash = sha256_file(target)
            if actual_hash == recorded["sha256"]:
                print(f"{filename}: already present (sha256={actual_hash[:12]}...)")
                continue

        url = BASE_URL_TEMPLATE.format(release=release, filename=filename)
        used_release = release
        try:
            print(f"{filename}: downloading from {url} ...")
            download_url(url, target)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                used_release, fallback_url = find_fallback_url(filename)
                print(
                    f"{filename}: not in {release}, falling back to {used_release} ({fallback_url}) ..."
                )
                url = fallback_url
                download_url(url, target)
            else:
                raise

        digest = sha256_file(target)
        ver_line = extract_version_line(target)
        files_meta[filename] = {
            "file": filename,
            "release": used_release,
            "url": url,
            "downloaded_at": datetime.now(timezone.utc).isoformat(),
            "sha256": digest,
            "version_line": ver_line,
        }
        print(f"{filename}: downloaded (sha256={digest[:12]}..., version_line={ver_line})")

    save_versions(versions_path, versions)
    return versions


def main() -> int:
    parser = argparse.ArgumentParser(description="Download HPO data files and record versions.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data",
        help="Destination directory for HPO data files (default: ARDDS/data).",
    )
    parser.add_argument(
        "--release",
        default=DEFAULT_RELEASE,
        help=f"HPO GitHub release tag (default: {DEFAULT_RELEASE}).",
    )
    args = parser.parse_args()
    setup_data(args.data_dir, release=args.release)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
