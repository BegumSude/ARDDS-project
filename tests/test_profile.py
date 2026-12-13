from pathlib import Path

import pytest

from ardds.ontology import load_ontology
from ardds.profile import Profile

OBO_PATH = Path(__file__).resolve().parent.parent / "data" / "hp.obo"


@pytest.fixture(scope="module")
def onto():
    return load_ontology(OBO_PATH)


def test_state_transitions_mutually_exclusive():
    p = Profile()
    p.set_status("HP:0001250", "present")
    assert "HP:0001250" in p.observed
    assert "HP:0001250" not in p.excluded
    assert "HP:0001250" not in p.unknown

    p.set_status("HP:0001250", "absent")
    assert "HP:0001250" not in p.observed
    assert "HP:0001250" in p.excluded
    assert "HP:0001250" not in p.unknown

    p.set_status("HP:0001250", "unknown")
    assert "HP:0001250" not in p.observed
    assert "HP:0001250" not in p.excluded
    assert "HP:0001250" in p.unknown

    p.remove("HP:0001250")
    assert not (p.observed or p.excluded or p.unknown)


def test_invalid_status_raises():
    p = Profile()
    with pytest.raises(ValueError):
        p.set_status("HP:0001250", "excluded")


def test_canon_normalizes_alt_id(onto):
    alt, target = next(iter(onto.alt_to_id.items()))
    canonical = onto.canon(target)
    p = Profile(observed=[alt], onto=onto)
    assert canonical in p.observed
    assert alt not in p.observed

    # Removing via alt_id removes canonical term
    p.remove(alt)
    assert canonical not in p.observed


def test_serialization_roundtrip_and_label_isolation(onto):
    raw = {
        "observed": ["HP:0001250", "HP:0000252"],
        "excluded": ["HP:0000256"],
        "unknown": ["HP:0001252"],
        "age": "4y",
        "sex": "F",
        "disease_id": "OMIM:607208",
        "gene": "SCN1A",
        "variant": "c.1234G>A",
    }
    p = Profile.from_dict(raw, onto=onto)
    d = p.to_dict()
    assert d == {
        "observed": ["HP:0000252", "HP:0001250"],
        "excluded": ["HP:0000256"],
        "unknown": ["HP:0001252"],
        "age": "4y",
        "sex": "F",
    }
    assert not hasattr(p, "disease_id")
    assert not hasattr(p, "gene")
    assert not hasattr(p, "variant")
