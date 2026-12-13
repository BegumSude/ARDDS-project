from pathlib import Path

from ardds.evalset import Case, make_split
from ardds.profile import Profile


def _dummy_cases():
    return [
        Case("c1", "PMID:100", ("HP:0001250", "HP:0000252"), ("HP:0000256",), "OMIM:1", "HP:0000707", "disjoint"),
        Case("c2", "PMID:100", ("HP:0001250", "HP:0001252"), (), "OMIM:1", "HP:0000707", "disjoint"),
        Case("c3", "PMID:200", ("HP:0001263", "HP:0000252"), (), "OMIM:2", "HP:0000707", "overlapping"),
        Case("c4", "PMID:300", ("HP:0001250", "HP:0001263"), (), "OMIM:3", "HP:0000707", "disjoint"),
        Case("c5", "PMID:400", ("HP:0001250", "HP:0001252"), (), "OMIM:4", "HP:0000707", "disjoint"),
        Case("c6", "PMID:500", ("HP:0001250", "HP:0000252"), (), "OMIM:5", "HP:0000707", "overlapping"),
        Case("c7", "PMID:600", ("HP:0001250", "HP:0000252"), (), "OMIM:6", "HP:0000707", "disjoint"),
        Case("c8", "PMID:700", ("HP:0001250", "HP:0000252"), (), "OMIM:7", "HP:0000707", "disjoint"),
        Case("c9", "PMID:800", ("HP:0001250", "HP:0000252"), (), "OMIM:8", "HP:0000707", "disjoint"),
        Case("c10", "PMID:900", ("HP:0001250", "HP:0000252"), (), "OMIM:9", "HP:0000707", "disjoint"),
    ]


def test_make_split_zero_pmid_overlap_and_deterministic():
    cases = _dummy_cases()
    s1 = make_split(cases, seed=42, test_frac=0.3)
    s2 = make_split(cases, seed=42, test_frac=0.3)
    assert s1 == s2

    dev_pmids = set(s1["dev_pmids"])
    test_pmids = set(s1["test_pmids"])
    assert dev_pmids.isdisjoint(test_pmids)

    # c1 and c2 share PMID:100 -> must be in the same split
    assert s1["case_to_split"]["c1"] == s1["case_to_split"]["c2"]
    assert s1["n_dev_cases"] + s1["n_test_cases"] == len(cases)


def test_case_to_profile_has_no_labels():
    c = _dummy_cases()[0]
    p = c.to_profile()
    assert isinstance(p, Profile)
    assert p.observed == {"HP:0001250", "HP:0000252"}
    assert p.excluded == {"HP:0000256"}
    assert not hasattr(p, "disease")
    assert not hasattr(p, "pmid")
    assert not hasattr(p, "leak")
    d = p.to_dict()
    assert set(d.keys()) == {"observed", "excluded", "unknown", "age", "sex"}
