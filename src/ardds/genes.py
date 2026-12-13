"""Reference gene lookup for candidate OMIM diseases (U6 / R7)."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

GENE_SOURCE_LABEL = "HPO genes_to_disease.txt"
FIXED_TEST_NOTE = "no verified test recommendation"


class Genes:
    """Disease-to-gene reference table with source/version attribution and zero test recommendations."""

    def __init__(self, disease_to_genes: dict[str, list[str]], version: str) -> None:
        self._disease_to_genes = disease_to_genes
        self.version = version

    def for_disease(self, dis: str) -> dict[str, Any]:
        """Return reference genes for a disease with fixed non-recommendation note."""
        symbols = self._disease_to_genes.get(dis, ())
        return {
            "genes": [
                {
                    "symbol": sym,
                    "source": GENE_SOURCE_LABEL,
                    "version": self.version,
                }
                for sym in symbols
            ],
            "test_note": FIXED_TEST_NOTE,
        }


def _resolve_version(versions_path: Path) -> str:
    data = json.loads(versions_path.read_text(encoding="utf-8"))
    entry = data.get("files", {}).get("genes_to_disease.txt", {})
    ver = entry.get("version_line") or entry.get("release") or data.get("release")
    if not ver:
        raise ValueError(f"Could not determine genes_to_disease.txt version from {versions_path}")
    return str(ver)


def load_genes(path: str | Path, versions_path: str | Path) -> Genes:
    """Load gene-to-disease mappings from HPO genes_to_disease.txt and VERSIONS.json."""
    gpath = Path(path)
    vpath = Path(versions_path)
    version = _resolve_version(vpath)

    mapping: dict[str, set[str]] = defaultdict(set)
    with gpath.open("r", encoding="utf-8") as f:
        header: list[str] | None = None
        for line in f:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\r\n").split("\t")
            if header is None:
                header = parts
                col = {name: i for i, name in enumerate(header)}
                idx_sym = col["gene_symbol"]
                idx_dis = col["disease_id"]
                continue
            if len(parts) <= max(idx_sym, idx_dis):
                continue
            sym = parts[idx_sym].strip()
            dis = parts[idx_dis].strip()
            if sym and dis:
                mapping[dis].add(sym)

    sorted_mapping = {dis: sorted(syms) for dis, syms in mapping.items()}
    return Genes(disease_to_genes=sorted_mapping, version=version)
