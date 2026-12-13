from pathlib import Path

import pytest

from ardds.annotations import Annotations, load_hpoa
from ardds.explain import explain
from ardds.ontology import load_ontology
from ardds.profile import Profile
from ardds.rank import load_config, rank

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


@pytest.fixture(scope="module")
def resources():
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    cfg = load_config(ROOT / "config" / "ranker.json")
    return onto, ann, cfg


def test_exact_broader_conflicting_and_not_recorded(resources):
    onto, ann, _ = resources
    # Find a child of HP:0001250 (Seizure)
    seizure_child = next(
        tid
        for tid, info in onto.terms.items()
        if not info["obsolete"] and "HP:0001250" in info["parents"]
    )
    mini_ann = Annotations(
        profiles={
            "OMIM:999999": {
                "HP:0000252": {"freq": 0.9, "onset": None},   # Microcephaly -> exact
                "HP:0001250": {"freq": 0.8, "onset": None},   # Seizure -> broader via child
                "HP:0000256": {"freq": 0.7, "onset": None},   # Macrocephaly -> patient_absent
                "HP:0001252": {"freq": 0.6, "onset": None},   # Hypotonia -> unknown -> not_recorded
                "HP:0001263": {"freq": 0.95, "onset": None},  # GDD -> not_recorded (higher freq)
            }
        },
        negated={"OMIM:999999": {"HP:0000365"}},  # Hearing impairment -> disease_negated
        names={"OMIM:999999": "Synthetic Test Syndrome"},
        refs={"OMIM:999999": set()},
        ic=ann.ic,
        groups={"OMIM:999999": "HP:0000707"},
    )
    p = Profile(
        observed=["HP:0000252", seizure_child, "HP:0000365"],
        excluded=["HP:0000256"],
        unknown=["HP:0001252"],
        onto=onto,
    )
    exp = explain(p, "OMIM:999999", mini_ann, onto)

    assert {"patient": "HP:0000252", "disease": "HP:0000252", "match": "exact"} in exp["matched"]
    assert {"patient": seizure_child, "disease": "HP:0001250", "match": "broader"} in exp["matched"]
    assert {"term": "HP:0000256", "reason": "patient_absent"} in exp["conflicting"]
    assert {"term": "HP:0000365", "reason": "disease_negated"} in exp["conflicting"]
    # Unknown must NOT be in conflicting
    assert all(c["term"] != "HP:0001252" for c in exp["conflicting"])
    # Not recorded sorted descending by freq
    nr_terms = [item["term"] for item in exp["not_recorded"]]
    assert nr_terms == ["HP:0001263", "HP:0001252"]


def test_not_recorded_capped_at_10(resources):
    onto, ann, _ = resources
    big_dis = next(d for d, prof in ann.profiles.items() if len(prof) >= 20)
    terms = sorted(ann.profiles[big_dis].keys())
    p = Profile(observed=terms[:2], onto=onto)
    exp = explain(p, big_dis, ann, onto)
    assert len(exp["not_recorded"]) <= 10
    freqs = [item["freq"] for item in exp["not_recorded"]]
    assert freqs == sorted(freqs, reverse=True)


def test_synthetic_20_profiles_all_candidates_have_three_lists(resources):
    onto, ann, cfg = resources
    diseases = [d for d in sorted(ann.profiles.keys()) if len(ann.profiles[d]) >= 4][:20]
    assert len(diseases) == 20
    checked = 0
    for d in diseases:
        terms = sorted(ann.profiles[d].keys())
        p = Profile(observed=terms[:3], excluded=[terms[3]], onto=onto)
        out = rank(p, ann, onto, cfg, k=5)
        assert not out["abstain"]
        for cand in out["candidates"]:
            exp = explain(p, cand["disease_id"], ann, onto)
            assert set(exp.keys()) == {"matched", "conflicting", "not_recorded"}
            assert isinstance(exp["matched"], list)
            assert isinstance(exp["conflicting"], list)
            assert isinstance(exp["not_recorded"], list)
            assert len(exp["not_recorded"]) <= 10
            checked += 1
    assert checked == 100
