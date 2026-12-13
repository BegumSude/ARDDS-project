"""Fast HPO term search over labels and synonyms (U3 / R1)."""

from __future__ import annotations

import bisect
import math
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

from ardds.ontology import Ontology

_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]+")
_SPACE_RE = re.compile(r"\s+")

_STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "of",
        "in",
        "on",
        "at",
        "to",
        "for",
        "with",
        "by",
        "from",
        "and",
        "or",
        "as",
        "is",
        "are",
        "be",
        "been",
        "since",
        "during",
        "into",
        "within",
        "both",
        "exam",
        "pattern",
    }
)


def normalize_text(text: str) -> str:
    """Lowercase and strip punctuation, collapsing whitespace."""
    cleaned = _NON_ALNUM_RE.sub(" ", text.lower())
    return _SPACE_RE.sub(" ", cleaned).strip()


def _stem_token(tok: str) -> str:
    """Light, general English morphological stemmer (plurals and basic suffixes)."""
    n = len(tok)
    if n <= 3:
        return tok
    if n > 4 and tok.endswith("ies"):
        return tok[:-3] + "y"
    if n > 4 and (
        tok.endswith("ches")
        or tok.endswith("shes")
        or tok.endswith("xes")
        or tok.endswith("zes")
        or tok.endswith("ses")
    ):
        return tok[:-2]
    if n > 3 and tok.endswith("s") and not tok.endswith("ss") and not tok.endswith("us") and not tok.endswith("is"):
        return tok[:-1]
    if n > 5 and tok.endswith("ing"):
        return tok[:-3]
    if n > 5 and tok.endswith("ed"):
        return tok[:-2]
    return tok


def _content_stems(norm_text: str) -> frozenset[str]:
    raw_toks = norm_text.split()
    filtered = [t for t in raw_toks if t not in _STOP_WORDS]
    if not filtered:
        filtered = raw_toks
    return frozenset(_stem_token(t) for t in filtered)


@dataclass(frozen=True, slots=True)
class _Entry:
    term_id: str
    name: str
    matched_text: str
    norm_text: str
    tokens: frozenset[str]
    stems: frozenset[str]
    idf_sum: float
    kind: str  # "label" | "synonym"
    kind_rank: int  # 0 for label, 1 for synonym
    text_len: int


class _SearchIndex:
    """Inverted stem + prefix index with IDF weighting, built once per Ontology."""

    def __init__(self, onto: Ontology) -> None:
        raw_items: list[tuple[str, str, str, str, frozenset[str], frozenset[str], str, int, int]] = []
        exact_map: dict[str, list[int]] = defaultdict(list)
        stem_map: dict[str, list[int]] = defaultdict(list)

        for tid, info in onto.terms.items():
            if info["obsolete"]:
                continue
            name = info["name"]
            if name:
                norm = normalize_text(name)
                if norm:
                    idx = len(raw_items)
                    toks = frozenset(norm.split())
                    stems = _content_stems(norm)
                    raw_items.append((tid, name, name, norm, toks, stems, "label", 0, len(norm)))
                    exact_map[norm].append(idx)
                    for st in stems:
                        stem_map[st].append(idx)

            for syn in info["synonyms"]:
                norm = normalize_text(syn)
                if not norm:
                    continue
                idx = len(raw_items)
                toks = frozenset(norm.split())
                stems = _content_stems(norm)
                raw_items.append((tid, name, syn, norm, toks, stems, "synonym", 1, len(norm)))
                exact_map[norm].append(idx)
                for st in stems:
                    stem_map[st].append(idx)

        n_entries = max(1, len(raw_items))
        idf: dict[str, float] = {
            st: math.log((n_entries + 1.0) / (len(postings) + 1.0)) + 1.0
            for st, postings in stem_map.items()
        }

        entries: list[_Entry] = []
        for tid, name, mtext, norm, toks, stems, kind, krank, tlen in raw_items:
            idf_sum = sum(idf.get(st, 1.0) for st in stems)
            entries.append(
                _Entry(
                    term_id=tid,
                    name=name,
                    matched_text=mtext,
                    norm_text=norm,
                    tokens=toks,
                    stems=stems,
                    idf_sum=idf_sum,
                    kind=kind,
                    kind_rank=krank,
                    text_len=tlen,
                )
            )

        self.entries = entries
        self.exact_map = dict(exact_map)
        self.stem_map = dict(stem_map)
        self.idf = idf
        self.sorted_stems = sorted(self.stem_map.keys())

    def _stems_with_prefix(self, prefix: str, limit: int = 120) -> list[str]:
        i = bisect.bisect_left(self.sorted_stems, prefix)
        out: list[str] = []
        n = len(self.sorted_stems)
        while i < n and len(out) < limit:
            st = self.sorted_stems[i]
            if not st.startswith(prefix):
                break
            out.append(st)
            i += 1
        return out

    def search(self, query: str, k: int = 10) -> list[dict[str, Any]]:
        norm_q = normalize_text(query)
        if not norm_q or k <= 0:
            return []

        q_stems = _content_stems(norm_q)
        if not q_stems:
            return []

        idf = self.idf
        default_idf = math.log(len(self.entries) + 1.0) + 1.0
        q_idf_sum = sum(idf.get(st, default_idf) for st in q_stems)

        candidate_indices: set[int] = set()
        if norm_q in self.exact_map:
            candidate_indices.update(self.exact_map[norm_q])

        for qs in q_stems:
            if qs in self.stem_map:
                candidate_indices.update(self.stem_map[qs])
            if len(qs) >= 4:
                for pst in self._stems_with_prefix(qs):
                    if pst != qs:
                        candidate_indices.update(self.stem_map[pst])

        if not candidate_indices:
            return []

        best_by_term: dict[str, tuple[tuple, _Entry]] = {}
        entries = self.entries

        for idx in candidate_indices:
            e = entries[idx]
            if e.norm_text == norm_q:
                tier = 0
                score_a = 1.0
                score_b = 1.0
            elif e.norm_text.startswith(norm_q):
                tier = 1
                score_a = len(norm_q) / e.text_len
                score_b = 1.0
            elif q_stems.issubset(e.stems):
                tier = 2
                score_a = q_idf_sum / e.idf_sum if e.idf_sum > 0 else 0.0
                score_b = len(q_stems) / len(e.stems)
            else:
                shared = q_stems.intersection(e.stems)
                if shared:
                    shared_idf = sum(idf.get(st, 1.0) for st in shared)
                    # IDF-weighted Dice / F1 balances query recall and entry conciseness
                    f1 = (2.0 * shared_idf) / (q_idf_sum + e.idf_sum) if (q_idf_sum + e.idf_sum) > 0 else 0.0
                    entry_cov = shared_idf / e.idf_sum if e.idf_sum > 0 else 0.0
                    tier = 3
                    score_a = f1
                    score_b = entry_cov
                else:
                    pref_idf = sum(
                        idf.get(qs, 1.0)
                        for qs in q_stems
                        if len(qs) >= 4 and any(es.startswith(qs) for es in e.stems)
                    )
                    if pref_idf <= 0.0:
                        continue
                    tier = 4
                    score_a = (2.0 * pref_idf) / (q_idf_sum + e.idf_sum)
                    score_b = pref_idf / e.idf_sum if e.idf_sum > 0 else 0.0

            key = (
                tier,
                -round(score_a, 8),
                -round(score_b, 8),
                e.kind_rank,
                e.text_len,
                e.term_id,
            )
            prev = best_by_term.get(e.term_id)
            if prev is None or key < prev[0]:
                best_by_term[e.term_id] = (key, e)

        ranked = sorted(best_by_term.values(), key=lambda item: item[0])[:k]
        return [
            {
                "id": e.term_id,
                "name": e.name,
                "matched_text": e.matched_text,
                "kind": e.kind,
            }
            for _, e in ranked
        ]


def _get_index(onto: Ontology) -> _SearchIndex:
    idx = getattr(onto, "_search_index", None)
    if idx is None:
        idx = _SearchIndex(onto)
        setattr(onto, "_search_index", idx)
    return idx


def search_terms(onto: Ontology, query: str, k: int = 10) -> list[dict[str, Any]]:
    """Search non-obsolete HPO terms by label and synonym."""
    return _get_index(onto).search(query, k=k)
