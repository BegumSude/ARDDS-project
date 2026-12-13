"""Semantic HPO search (R1): fusion logic with a stub embedder (no model needed)."""

from pathlib import Path

import numpy as np
import pytest

from ardds.ontology import load_ontology
from ardds.search import search_terms
from ardds.semantic import SemanticIndex, hybrid_search, load_semantic_index, term_document

OBO_PATH = Path(__file__).resolve().parent.parent / "data" / "hp.obo"
VSD = "HP:0001629"  # Ventricular septal defect
SEIZURE = "HP:0001250"


@pytest.fixture(scope="module")
def onto():
    return load_ontology(OBO_PATH)


def _stub_index(onto, target: str) -> SemanticIndex:
    """Every query embeds onto `target`; other terms get orthogonal vectors."""
    ids = [SEIZURE, VSD, "HP:0000252"]
    matrix = np.eye(3, dtype=np.float32)
    vec = matrix[ids.index(target)]
    return SemanticIndex(ids=ids, matrix=matrix, embed=lambda texts: np.tile(vec, (len(texts), 1)))


def test_term_document_has_label_and_definition(onto):
    doc = term_document(onto.terms[VSD])
    assert doc.startswith("Ventricular septal defect")
    assert "ventric" in doc.lower() and len(doc) <= 600


def test_without_index_equals_lexical(onto):
    q = "recurrent seizures"
    assert hybrid_search(onto, q, None, k=10) == search_terms(onto, q, k=10)


def test_semantic_hit_added_for_paraphrase(onto):
    q = "hole between heart ventricles"
    lexical_top3 = [h["id"] for h in search_terms(onto, q, k=3)]
    assert VSD not in lexical_top3  # the lexical index alone misses this paraphrase
    res = hybrid_search(onto, q, _stub_index(onto, VSD), k=10)
    assert VSD in [h["id"] for h in res][:3]


def test_exact_match_stays_first(onto):
    res = hybrid_search(onto, "seizure", _stub_index(onto, VSD), k=10)
    assert res[0]["id"] == SEIZURE
    assert len(res) <= 10 and len({h["id"] for h in res}) == len(res)


def test_backend_none_switches_off(onto):
    assert load_semantic_index(onto, backend="none") is None


def test_missing_cache_gives_none(onto, tmp_path):
    assert load_semantic_index(onto, cache=tmp_path / "missing.npz") is None
