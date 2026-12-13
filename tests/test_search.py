import time
from pathlib import Path

import numpy as np
import pytest

from ardds.ontology import load_ontology
from ardds.search import normalize_text, search_terms

OBO_PATH = Path(__file__).resolve().parent.parent / "data" / "hp.obo"


@pytest.fixture(scope="module")
def onto():
    return load_ontology(OBO_PATH)


def test_normalize_text():
    assert normalize_text("  Seizure, focal-onset! ") == "seizure focal onset"


def test_seizure_and_macrocephaly_top3(onto):
    res_seizure = search_terms(onto, "seizure", k=10)
    assert len(res_seizure) > 0
    assert "HP:0001250" in [r["id"] for r in res_seizure[:3]]
    assert res_seizure[0]["id"] == "HP:0001250"
    assert res_seizure[0]["kind"] == "label"

    res_macro = search_terms(onto, "macrocephaly", k=10)
    assert len(res_macro) > 0
    assert "HP:0000256" in [r["id"] for r in res_macro[:3]]
    assert res_macro[0]["id"] == "HP:0000256"


def test_synonym_and_no_obsolete(onto):
    res = search_terms(onto, "epileptic seizure", k=10)
    ids = [r["id"] for r in res[:3]]
    assert "HP:0001250" in ids
    syn_hit = next(r for r in res if r["id"] == "HP:0001250")
    assert syn_hit["kind"] == "synonym"
    # No obsolete terms returned
    for r in res:
        assert not onto.terms[r["id"]]["obsolete"]


def test_empty_query(onto):
    assert search_terms(onto, "") == []
    assert search_terms(onto, "   !!!") == []


def test_latency_200_queries_p95_under_50ms(onto):
    # Warm up index once
    search_terms(onto, "seizure", k=10)
    base_queries = [
        "seizure",
        "macrocephaly",
        "hypotonia",
        "global developmental delay",
        "ataxia",
        "microcephaly",
        "epilepsy",
        "nystagmus",
        "intellectual disability",
        "scoliosis",
        "hearing impairment",
        "optic atrophy",
        "spasticity",
        "dystonia",
        "tremor",
        "feeding difficulties",
        "short stature",
        "cleft palate",
        "cardiomyopathy",
        "ptosis",
    ]
    queries = (base_queries * 10)[:200]
    times_ms = []
    for q in queries:
        t0 = time.perf_counter()
        search_terms(onto, q, k=10)
        times_ms.append((time.perf_counter() - t0) * 1000.0)
    p95 = float(np.percentile(times_ms, 95))
    assert p95 < 50.0, f"Search p95={p95:.2f}ms >= 50ms"
