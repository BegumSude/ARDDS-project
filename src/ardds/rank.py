"""C1 (Jaccard) and C2 (propagated IC-weighted) disease ranking engine (U4 / R3, R4, R9)."""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from ardds.annotations import Annotations
from ardds.ontology import Ontology
from ardds.profile import Profile

ABSTAIN_MESSAGE = "Insufficient phenotype evidence"
TIE_DECIMALS = 9

DEFAULT_CONFIG: dict[str, Any] = {
    "use_frequency": False,
    "freq_floor": 0.1,
    "absent_penalty": 0.0,
    "normalize": "none",
}


def load_config(path: str | Path) -> dict[str, Any]:
    """Load ranker configuration JSON with defaults for any omitted keys."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    cfg = dict(DEFAULT_CONFIG)
    cfg.update(raw)
    return cfg


class _RankIndex:
    """Inverted indices cached on Annotations for fast C1/C2 ranking."""

    def __init__(self, ann: Annotations, onto: Ontology) -> None:
        all_diseases = sorted(ann.profiles.keys())
        self.all_diseases: list[str] = all_diseases

        # Propagated term -> list of (disease_id, propagated_max_freq)
        prop_inv: dict[str, list[tuple[str, float]]] = defaultdict(list)
        # Raw term -> list of disease_id (for C1 Jaccard)
        raw_inv: dict[str, list[str]] = defaultdict(list)
        # Negated term -> list of disease_id (for disease_negated penalty)
        neg_inv: dict[str, list[str]] = defaultdict(list)
        # Disease total propagated IC (normalize="disease_ic" divides by its square root)
        dis_ic_sum: dict[str, float] = {}
        # Disease raw term count (for C1 Jaccard denominator)
        dis_raw_len: dict[str, int] = {}

        ic = ann.ic
        for dis in all_diseases:
            prof = ann.profiles[dis]
            dis_raw_len[dis] = len(prof)
            anc_freq: dict[str, float] = {}

            for term, meta in prof.items():
                raw_inv[term].append(dis)
                f = float(meta.get("freq", 0.5))
                for anc in onto.ancestors(term):
                    prev = anc_freq.get(anc)
                    if prev is None or f > prev:
                        anc_freq[anc] = f

            total_ic = 0.0
            for anc, max_f in anc_freq.items():
                w_ic = ic.get(anc)
                if w_ic is not None:
                    prop_inv[anc].append((dis, max_f))
                    total_ic += w_ic
            dis_ic_sum[dis] = total_ic

            for neg_term in ann.negated.get(dis, ()):
                neg_inv[neg_term].append(dis)

        self.prop_inv = dict(prop_inv)
        self.raw_inv = dict(raw_inv)
        self.neg_inv = dict(neg_inv)
        self.dis_ic_sum = dis_ic_sum
        self.dis_raw_len = dis_raw_len

        # Also keep simple list-only propagated inverted index for fast unweighted C2
        self.prop_inv_ids: dict[str, list[str]] = {
            t: [d for d, _ in lst] for t, lst in self.prop_inv.items()
        }


def _get_rank_index(ann: Annotations, onto: Ontology) -> _RankIndex:
    idx = getattr(ann, "_rank_index", None)
    if idx is None:
        idx = _RankIndex(ann, onto)
        setattr(ann, "_rank_index", idx)
    return idx


def rank_all(
    profile: Profile,
    ann: Annotations,
    onto: Ontology,
    cfg: dict[str, Any] | None = None,
) -> list[tuple[str, float]]:
    """Score and deterministically rank all OMIM diseases using C2."""
    if not isinstance(profile, Profile):
        raise TypeError("rank_all accepts only a Profile instance (R9).")

    config = DEFAULT_CONFIG if cfg is None else {**DEFAULT_CONFIG, **cfg}
    use_freq = bool(config["use_frequency"])
    freq_floor = float(config["freq_floor"])
    absent_penalty = float(config["absent_penalty"])
    normalize = str(config["normalize"])

    idx = _get_rank_index(ann, onto)
    ic = ann.ic

    # Propagated patient observed terms
    patient_anc: set[str] = set()
    for term in profile.observed:
        for anc in onto.ancestors(term):
            if anc in ic:
                patient_anc.add(anc)

    scores: dict[str, float] = defaultdict(float)

    if use_freq:
        prop_inv = idx.prop_inv
        for t in patient_anc:
            postings = prop_inv.get(t)
            if not postings:
                continue
            w = ic[t]
            for dis, f in postings:
                eff_f = f if f > freq_floor else freq_floor
                scores[dis] += w * eff_f
    else:
        prop_inv_ids = idx.prop_inv_ids
        for t in patient_anc:
            postings = prop_inv_ids.get(t)
            if not postings:
                continue
            w = ic[t]
            for dis in postings:
                scores[dis] += w

    if absent_penalty > 0.0:
        # Patient absent vs disease positive (propagated)
        if profile.excluded:
            excluded_canon = {onto.canon(t) for t in profile.excluded}
            if use_freq:
                prop_inv = idx.prop_inv
                for ex in excluded_canon:
                    w = ic.get(ex)
                    if w is None:
                        continue
                    postings = prop_inv.get(ex)
                    if not postings:
                        continue
                    for dis, f in postings:
                        eff_f = f if f > freq_floor else freq_floor
                        scores[dis] -= absent_penalty * w * eff_f
            else:
                prop_inv_ids = idx.prop_inv_ids
                for ex in excluded_canon:
                    w = ic.get(ex)
                    if w is None:
                        continue
                    postings = prop_inv_ids.get(ex)
                    if not postings:
                        continue
                    pen = absent_penalty * w
                    for dis in postings:
                        scores[dis] -= pen

        # Patient observed vs disease NOT annotations
        if profile.observed and idx.neg_inv:
            for obs in profile.observed:
                cid = onto.canon(obs)
                neg_diseases = idx.neg_inv.get(cid)
                if not neg_diseases:
                    continue
                w = ic.get(cid, 0.0)
                if w > 0.0:
                    pen = absent_penalty * w
                    for dis in neg_diseases:
                        scores[dis] -= pen

    if normalize == "disease_ic":
        # PLAN.md §3A U4 (Revizyon 4): score / sqrt(total propagated IC of the disease profile).
        dis_ic_sum = idx.dis_ic_sum
        for dis in list(scores.keys()):
            denom = dis_ic_sum.get(dis, 0.0)
            if denom > 0.0:
                scores[dis] /= math.sqrt(denom)

    # Include all OMIM diseases (0.0 for diseases with no overlap) with deterministic tie-break
    results = [(dis, scores.get(dis, 0.0)) for dis in idx.all_diseases]
    results.sort(key=lambda item: (-item[1], item[0]))
    return results


def rank_c1(
    profile: Profile,
    ann: Annotations,
    onto: Ontology,
) -> list[tuple[str, float]]:
    """Baseline C1: raw-term Jaccard similarity across all OMIM diseases."""
    if not isinstance(profile, Profile):
        raise TypeError("rank_c1 accepts only a Profile instance (R9).")

    idx = _get_rank_index(ann, onto)
    obs = {onto.canon(t) for t in profile.observed}
    n_obs = len(obs)

    inter_counts: dict[str, int] = defaultdict(int)
    raw_inv = idx.raw_inv
    for t in obs:
        for dis in raw_inv.get(t, ()):
            inter_counts[dis] += 1

    dis_raw_len = idx.dis_raw_len
    results: list[tuple[str, float]] = []
    for dis in idx.all_diseases:
        inter = inter_counts.get(dis, 0)
        if inter == 0:
            score = 0.0
        else:
            union = n_obs + dis_raw_len[dis] - inter
            score = inter / union if union > 0 else 0.0
        results.append((dis, score))

    results.sort(key=lambda item: (-item[1], item[0]))
    return results


def rank(
    profile: Profile,
    ann: Annotations,
    onto: Ontology,
    cfg: dict[str, Any] | None = None,
    k: int = 5,
) -> dict[str, Any]:
    """Rank OMIM diseases and return at most k candidates (abstains if <2 observed terms)."""
    if not isinstance(profile, Profile):
        raise TypeError("rank accepts only a Profile instance (R9).")

    if len(profile.observed) < 2:
        return {
            "abstain": True,
            "message": ABSTAIN_MESSAGE,
            "candidates": [],
        }

    ranked = rank_all(profile, ann, onto, cfg=cfg)
    top_k = ranked[: max(0, k)]
    # Tie information (display only; does not change ordering or evaluation metrics).
    # C2 scores depend only on which patient ancestors a disease covers, so many diseases
    # can share exactly the same score; within a tie the order is by disease_id only.
    score_counts = Counter(round(score, TIE_DECIMALS) for _, score in ranked)
    candidates = [
        {
            "disease_id": dis,
            "name": ann.names.get(dis, dis),
            "rank": i + 1,
            "score": score,
            "tied_with": score_counts[round(score, TIE_DECIMALS)],
        }
        for i, (dis, score) in enumerate(top_k)
    ]
    max_tied = max((c["tied_with"] for c in candidates), default=1)
    return {
        "abstain": False,
        "message": None,
        "candidates": candidates,
        "tie_note": tie_note(max_tied) if max_tied > 1 else None,
    }


def tie_note(n_tied: int) -> str:
    """Plain-language warning shown when displayed candidates share a score with others."""
    return (
        f"Up to {n_tied} diseases share the same match level as the candidates shown. "
        "Within a shared level, order is by OMIM number only and carries no meaning. "
        "Add more specific findings to separate them."
    )
