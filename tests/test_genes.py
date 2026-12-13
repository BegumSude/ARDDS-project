from pathlib import Path

import pytest

from ardds.annotations import load_hpoa
from ardds.genes import FIXED_TEST_NOTE, GENE_SOURCE_LABEL, load_genes
from ardds.ontology import load_ontology

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(scope="module")
def genes():
    return load_genes(DATA_DIR / "genes_to_disease.txt", DATA_DIR / "VERSIONS.json")


def test_known_disease_has_attributed_genes(genes):
    # OMIM:607208 is Dravet syndrome (SCN1A)
    info = genes.for_disease("OMIM:607208")
    assert info["test_note"] == FIXED_TEST_NOTE
    symbols = [g["symbol"] for g in info["genes"]]
    assert "SCN1A" in symbols
    for g in info["genes"]:
        assert g["source"] == GENE_SOURCE_LABEL
        assert g["version"]
        assert "recommend" not in g["source"].lower()


def test_unknown_disease_returns_empty_and_fixed_note(genes):
    info = genes.for_disease("OMIM:0000000")
    assert info["genes"] == []
    assert info["test_note"] == FIXED_TEST_NOTE


def test_r7_zero_unattributed_entries_and_coverage(genes):
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)

    covered = 0
    unattributed = 0
    for dis in ann.profiles:
        info = genes.for_disease(dis)
        assert info["test_note"] == FIXED_TEST_NOTE
        if info["genes"]:
            covered += 1
            for g in info["genes"]:
                if not g.get("source") or not g.get("version"):
                    unattributed += 1
    assert unattributed == 0
    coverage = covered / ann.N
    assert coverage > 0.5
