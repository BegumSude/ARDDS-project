from pathlib import Path

import pytest

from ardds.ontology import PHENOTYPIC_ABNORMALITY_ID, load_ontology

OBO_PATH = Path(__file__).resolve().parent.parent / "data" / "hp.obo"


@pytest.fixture(scope="module")
def onto():
    return load_ontology(OBO_PATH)


def test_seizure_ancestors_and_top_level(onto):
    assert "HP:0001250" in onto.terms
    assert onto.terms["HP:0001250"]["name"] == "Seizure"
    anc = onto.ancestors("HP:0001250")
    assert isinstance(anc, set)
    assert "HP:0001250" in anc
    assert "HP:0000707" in anc  # Abnormality of the nervous system
    assert PHENOTYPIC_ABNORMALITY_ID in anc
    assert "HP:0000707" in onto.top_level("HP:0001250")


def test_term_and_synonym_counts(onto):
    non_obsolete = [t for t in onto.terms.values() if not t["obsolete"]]
    syn_count = sum(len(t["synonyms"]) for t in non_obsolete)
    assert len(onto.terms) > 15000
    assert syn_count > 20000
    assert len(onto.top_level_terms) >= 20


def test_canon_resolves_alt_id_and_replaced_by(onto):
    assert len(onto.alt_to_id) > 0
    alt, target = next(iter(onto.alt_to_id.items()))
    assert onto.canon(alt) == onto.canon(target)

    if onto.replaced_by:
        obs, repl = next(iter(onto.replaced_by.items()))
        assert onto.canon(obs) == onto.canon(repl)


def test_ancestors_is_cached(onto):
    a1 = onto.ancestors("HP:0001250")
    a2 = onto.ancestors("HP:0001250")
    assert a1 is a2
