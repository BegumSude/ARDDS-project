from pathlib import Path

from ardds.common_findings import COMMON_FINDINGS, fold, match_common
from ardds.ontology import load_ontology

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_common_findings_ids_and_labels_match_hpo():
    onto = load_ontology(DATA_DIR / "hp.obo")
    ids = [row[1] for row in COMMON_FINDINGS]
    assert len(ids) == len(set(ids))
    for _cat, tid, en, tr in COMMON_FINDINGS:
        assert onto.canon(tid) == tid, tid
        term = onto.terms[tid]
        assert not term.get("obsolete"), tid
        assert term["name"] == en, (tid, term["name"], en)
        assert tr.strip()


def test_fold_and_match():
    assert fold("İşitme Kaybı") == "isitme kaybi"
    assert [r[1] for r in match_common("nobet")] == ["HP:0001250"]
    assert [r[1] for r in match_common("Seizure")] == ["HP:0001250"]
    assert match_common("x") == []
