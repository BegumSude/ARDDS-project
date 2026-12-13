import time
from pathlib import Path

import numpy as np
import pytest

from ardds.annotations import load_hpoa
from ardds.ontology import load_ontology
from ardds.profile import Profile
from ardds.rank import ABSTAIN_MESSAGE, load_config, rank, rank_all, rank_c1

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"


@pytest.fixture(scope="module")
def engine():
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    cfg = load_config(CFG_PATH)
    return onto, ann, cfg


def test_abstention_r4(engine):
    onto, ann, cfg = engine
    for terms in ([], ["HP:0001250"]):
        p = Profile(observed=terms, onto=onto)
        out = rank(p, ann, onto, cfg, k=5)
        assert out["abstain"] is True
        assert out["message"] == ABSTAIN_MESSAGE
        assert out["candidates"] == []

    p2 = Profile(observed=["HP:0001250", "HP:0000252"], onto=onto)
    out2 = rank(p2, ann, onto, cfg, k=5)
    assert out2["abstain"] is False
    assert out2["message"] is None
    assert len(out2["candidates"]) == 5
    assert [c["rank"] for c in out2["candidates"]] == [1, 2, 3, 4, 5]


def test_determinism(engine):
    onto, ann, cfg = engine
    p = Profile(
        observed=["HP:0001250", "HP:0001263", "HP:0000252"],
        excluded=["HP:0000256"],
        onto=onto,
    )
    r1 = rank(p, ann, onto, cfg, k=5)
    r2 = rank(p, ann, onto, cfg, k=5)
    assert r1 == r2


def test_absent_penalty_direction(engine):
    onto, ann, cfg = engine
    # Pick a known disease with >= 3 terms
    target_dis = next(d for d, prof in ann.profiles.items() if len(prof) >= 4)
    terms = sorted(ann.profiles[target_dis].keys())
    p_no_abs = Profile(observed=terms[:2], onto=onto)
    p_with_abs = Profile(observed=terms[:2], excluded=[terms[2]], onto=onto)

    cfg_pen = {**cfg, "absent_penalty": 0.5}
    s_no_abs = dict(rank_all(p_no_abs, ann, onto, cfg_pen))[target_dis]
    s_with_abs = dict(rank_all(p_with_abs, ann, onto, cfg_pen))[target_dis]
    assert s_with_abs < s_no_abs


def test_ancestor_matching_beats_c1_when_terms_differ(engine):
    onto, ann, cfg = engine
    # Find a disease with HP:0001250 (Seizure) and check a specific child of Seizure
    seizure_children = [
        tid
        for tid, info in onto.terms.items()
        if not info["obsolete"] and "HP:0001250" in info["parents"]
    ]
    assert seizure_children
    child_term = seizure_children[0]
    dis_with_seizure = next(
        d
        for d, prof in ann.profiles.items()
        if "HP:0001250" in prof and child_term not in prof
    )
    p = Profile(observed=[child_term], onto=onto)
    c2_score = dict(rank_all(p, ann, onto, cfg))[dis_with_seizure]
    c1_score = dict(rank_c1(p, ann, onto))[dis_with_seizure]
    assert c2_score > 0.0
    assert c1_score == 0.0


def test_rank_rejects_non_profile_r9(engine):
    onto, ann, cfg = engine
    with pytest.raises(TypeError):
        rank({"observed": ["HP:0001250", "HP:0000252"], "disease_id": "OMIM:1"}, ann, onto, cfg)


def test_latency_200_profiles_p95_under_300ms(engine):
    onto, ann, cfg = engine
    # Warm up inverted index
    sample_diseases = sorted(ann.profiles.keys())[:200]
    profiles = [
        Profile(observed=list(ann.profiles[d].keys())[:5], onto=onto)
        for d in sample_diseases
    ]
    rank(profiles[0], ann, onto, cfg, k=5)

    times_ms = []
    for p in profiles:
        t0 = time.perf_counter()
        rank(p, ann, onto, cfg, k=5)
        times_ms.append((time.perf_counter() - t0) * 1000.0)
    p95 = float(np.percentile(times_ms, 95))
    assert p95 < 300.0, f"Rank p95={p95:.2f}ms >= 300ms"


def test_tie_information_reported(engine):
    """Generic profiles produce large score ties; rank() must expose them (Revizyon 4)."""
    onto, ann, cfg = engine
    p = Profile(observed=["HP:0001250", "HP:0000252"], onto=onto)
    out = rank(p, ann, onto, cfg, k=5)
    full = rank_all(p, ann, onto, cfg)
    top_score = full[0][1]
    expected = sum(1 for _, s in full if abs(s - top_score) < 1e-9)
    assert out["candidates"][0]["tied_with"] == expected
    assert expected > 5
    assert out["tie_note"] is not None and "%" not in out["tie_note"]


def test_disease_ic_normalization_uses_sqrt(engine):
    """normalize='disease_ic' divides by sqrt(total propagated IC) (PLAN.md §3A U4, Revizyon 4)."""
    import math

    onto, ann, cfg = engine
    p = Profile(observed=["HP:0001250", "HP:0000252", "HP:0001263"], onto=onto)
    raw = dict(rank_all(p, ann, onto, {**cfg, "normalize": "none"}))
    norm = dict(rank_all(p, ann, onto, {**cfg, "normalize": "disease_ic"}))
    idx = ann._rank_index
    dis = next(d for d, s in raw.items() if s > 0)
    assert norm[dis] == pytest.approx(raw[dis] / math.sqrt(idx.dis_ic_sum[dis]))
