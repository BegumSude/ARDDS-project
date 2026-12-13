import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
REQUIRED_FILES = ("hp.obo", "phenotype.hpoa", "genes_to_disease.txt")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def test_data_files_and_versions_hashes():
    versions_path = DATA_DIR / "VERSIONS.json"
    assert versions_path.exists()
    meta = json.loads(versions_path.read_text(encoding="utf-8"))
    assert "files" in meta
    for fname in REQUIRED_FILES:
        fpath = DATA_DIR / fname
        assert fpath.exists(), f"Missing data file: {fname}"
        entry = meta["files"][fname]
        for key in ("file", "url", "downloaded_at", "sha256", "version_line"):
            assert key in entry, f"Missing key {key} for {fname}"
        assert _sha256(fpath) == entry["sha256"]
