"""Candidate disease explanation: matched, conflicting, and not_recorded lists (U5 / R5)."""

from __future__ import annotations

from typing import Any

from ardds.annotations import Annotations
from ardds.ontology import Ontology
from ardds.profile import Profile

MAX_NOT_RECORDED = 10


def explain(
    profile: Profile,
    dis: str,
    ann: Annotations,
    onto: Ontology,
    max_not_recorded: int = MAX_NOT_RECORDED,
) -> dict[str, list[dict[str, Any]]]:
    """Produce structured explanation lists for a candidate disease."""
    dis_prof = ann.profiles.get(dis, {})
    dis_neg = ann.negated.get(dis, set())
    ic = ann.ic

    obs = sorted({onto.canon(t) for t in profile.observed})
    exc = sorted({onto.canon(t) for t in profile.excluded})
    obs_set = set(obs)
    exc_set = set(exc)

    # 1. Matched: exact if patient term == disease term, else broader (ancestor/descendant, most specific)
    matched: list[dict[str, str]] = []
    matched_dis_terms: set[str] = set()

    for p_term in obs:
        if p_term in dis_prof:
            matched.append({"patient": p_term, "disease": p_term, "match": "exact"})
            matched_dis_terms.add(p_term)
            continue

        p_anc = onto.ancestors(p_term)
        broader_candidates: list[str] = []
        for d_term in dis_prof:
            if d_term in p_anc or p_term in onto.ancestors(d_term):
                broader_candidates.append(d_term)

        if broader_candidates:
            best_d = min(
                broader_candidates,
                key=lambda dt: (-ic.get(dt, 0.0), -len(onto.ancestors(dt)), dt),
            )
            matched.append({"patient": p_term, "disease": best_d, "match": "broader"})
            matched_dis_terms.add(best_d)

    # 2. Conflicting: patient_absent vs disease positive; patient_present vs disease NOT
    # Unknown terms are NEVER treated as conflicting.
    conflicting: list[dict[str, str]] = []
    for e_term in exc:
        if e_term in dis_prof:
            conflicting.append({"term": e_term, "reason": "patient_absent"})
    for p_term in obs:
        if p_term in dis_neg:
            conflicting.append({"term": p_term, "reason": "disease_negated"})

    # 3. Not recorded: annotated in disease, absent from patient's observed & excluded
    # (includes unrecorded and unknown terms), excluding terms already covered by matched.
    not_recorded_candidates: list[tuple[float, float, str]] = []
    for d_term, meta in dis_prof.items():
        if d_term in obs_set or d_term in exc_set or d_term in matched_dis_terms:
            continue
        freq = float(meta.get("freq", 0.5))
        not_recorded_candidates.append((-freq, -ic.get(d_term, 0.0), d_term))

    not_recorded_candidates.sort()
    not_recorded = [
        {"term": d_term, "freq": -neg_freq}
        for neg_freq, _, d_term in not_recorded_candidates[: max(0, max_not_recorded)]
    ]

    return {
        "matched": matched,
        "conflicting": conflicting,
        "not_recorded": not_recorded,
    }
