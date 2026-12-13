import time
from pathlib import Path

import pytest

from ardds.annotations import HPO_FREQ_MAP, load_hpoa, parse_frequency
from ardds.ontology import load_ontology

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@pytest.mark.parametrize(
    "raw,expected_val,expected_resolved",
    [
        ("HP:0040280", 1.0, True),
        ("HP:0040281", 0.895, True),
        ("HP:0040282", 0.545, True),
        ("HP:0040283", 0.17, True),
        ("HP:0040284", 0.025, True),
        ("HP:0040285", 0.0, True),
        ("3/4", 0.75, True),
        ("0/5", 0.0, True),
        ("1/1", 1.0, True),
        ("50%", 0.5, True),
        ("12.5%", 0.125, True),
        ("", 0.5, False),
        ("   ", 0.5, False),
        (None, 0.5, False),
        ("5/0", 0.5, False),
        ("7/4", 0.5, False),
        ("unknown", 0.5, False),
    ],
)
def test_parse_frequency_table(raw, expected_val, expected_resolved):
    val, resolved = parse_frequency(raw)
    assert val == pytest.approx(expected_val)
    assert resolved is expected_resolved


def test_hpo_freq_map_complete():
    assert len(HPO_FREQ_MAP) == 6


def test_load_hpoa_and_cached_speed():
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)

    # OMIM-only and N close to Ödev 2 (8,465)
    assert 8000 <= ann.N <= 9000
    assert all(dis.startswith("OMIM:") for dis in ann.profiles)

    # IC monotonic: specific term (Seizure) > general ancestor (Nervous system)
    assert ann.ic["HP:0001250"] > ann.ic["HP:0000707"] > 0.0

    # Negated structure exists for every disease (OMIM has 0 NOT rows in v2026-09-01)
    sample_dis = next(iter(ann.profiles))
    assert isinstance(ann.negated[sample_dis], set)

    # Refs contain PMIDs
    assert any(
        any(r.startswith("PMID:") for r in rset) for rset in ann.refs.values()
    )

    # Group assignment works
    grp = ann.group(sample_dis)
    assert grp is None or grp in onto.top_level_terms

    # Cached reload < 5 s
    t0 = time.perf_counter()
    ann2 = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    elapsed = time.perf_counter() - t0
    assert ann2.N == ann.N
    assert elapsed < 5.0


def test_not_qualifier_separated_from_profiles(tmp_path):
    onto = load_ontology(DATA_DIR / "hp.obo")
    hpoa = tmp_path / "mini.hpoa"
    hpoa.write_text(
        "#version: test\n"
        "database_id\tdisease_name\tqualifier\thpo_id\treference\tevidence\tonset\tfrequency\tsex\tmodifier\taspect\tbiocuration\n"
        "OMIM:100001\tTest Disease\t\tHP:0001250\tPMID:111\tPCS\t\tHP:0040281\t\t\tP\tHPO\n"
        "OMIM:100001\tTest Disease\tNOT\tHP:0000256\tPMID:222\tPCS\t\t\t\t\tP\tHPO\n"
        "OMIM:100001\tTest Disease\t\tHP:0000006\tPMID:333\tIEA\t\t\t\t\tI\tHPO\n"
        "ORPHA:999\tOther Disease\t\tHP:0001250\tPMID:444\tPCS\t\t\t\t\tP\tHPO\n",
        encoding="utf-8",
    )
    ann = load_hpoa(hpoa, onto, use_cache=False)
    assert ann.N == 1
    assert "OMIM:100001" in ann.profiles
    assert "ORPHA:999" not in ann.profiles
    assert "HP:0001250" in ann.profiles["OMIM:100001"]
    assert "HP:0000256" not in ann.profiles["OMIM:100001"]
    assert "HP:0000256" in ann.negated["OMIM:100001"]
    # Refs include all aspects (P and I)
    assert ann.refs["OMIM:100001"] == {"PMID:111", "PMID:222", "PMID:333"}
    assert ann.profiles["OMIM:100001"]["HP:0001250"]["freq"] == pytest.approx(0.895)

