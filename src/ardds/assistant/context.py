"""Immutable snapshot of one patient session for the assistant.

`build_case_context` copies what the deterministic engine already produced (the `rank()` result
shown on screen plus `explain()` per candidate) into frozen dataclasses. The assistant only ever
sees this snapshot, so it has no handle on the ranker and cannot reorder or rescore anything.

Privacy: age and sex are not copied (they are not used in ranking and the model does not need
them). Only HPO/OMIM identifiers, names and engine outputs leave the app.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Sequence

from ardds.annotations import Annotations
from ardds.explain import explain
from ardds.genes import Genes
from ardds.ontology import Ontology
from ardds.profile import Profile

MIN_PRESENT_FOR_RANKING = 2  # mirrors ardds.rank.rank(): abstains below 2 observed terms


@dataclass(frozen=True)
class Finding:
    term_id: str
    name: str
    status: str  # "present" | "absent" | "unknown"
    organ_systems: tuple[str, ...] = ()


@dataclass(frozen=True)
class MatchedFinding:
    patient_term: str
    patient_name: str
    disease_term: str
    disease_name: str
    match: str  # "exact" | "related"
    specificity: float  # information content of the patient term (higher = more specific)


@dataclass(frozen=True)
class ConflictFinding:
    term_id: str
    name: str
    reason: str  # "patient_absent" | "disease_negated"


@dataclass(frozen=True)
class MissingFinding:
    term_id: str
    name: str
    freq: float  # HPOA reference frequency, 0..1


@dataclass(frozen=True)
class Candidate:
    rank: int
    disease_id: str
    name: str
    tied_with: int
    matched: tuple[MatchedFinding, ...]
    conflicting: tuple[ConflictFinding, ...]
    not_recorded: tuple[MissingFinding, ...]
    genes: tuple[str, ...]


@dataclass(frozen=True)
class TopTwoComparison:
    first: str
    second: str
    shared_matches: tuple[str, ...]
    only_first: tuple[str, ...]
    only_second: tuple[str, ...]
    same_match_level: bool


@dataclass(frozen=True)
class CaseContext:
    present: tuple[Finding, ...]
    absent: tuple[Finding, ...]
    unknown: tuple[Finding, ...]
    abstain: bool
    candidates: tuple[Candidate, ...]
    max_tied: int
    red_flags: tuple[tuple[str, str], ...]  # (key, English label)
    conflicts_lower_score: bool
    top_two: TopTwoComparison | None = None
    organ_system_names: tuple[tuple[str, str], ...] = field(default=())

    @property
    def fingerprint(self) -> str:
        return hashlib.sha256(repr(self).encode("utf-8")).hexdigest()[:16]

    def candidate(self, rank: int) -> Candidate | None:
        for c in self.candidates:
            if c.rank == rank:
                return c
        return None

    def known_identifiers(self) -> frozenset[str]:
        ids: set[str] = set()
        for f in self.present + self.absent + self.unknown:
            ids.add(f.term_id)
        for c in self.candidates:
            ids.add(c.disease_id)
            for m in c.matched:
                ids.update((m.patient_term, m.disease_term))
            ids.update(x.term_id for x in c.conflicting)
            ids.update(x.term_id for x in c.not_recorded)
        return frozenset(ids)


def _name(onto: Ontology, tid: str) -> str:
    return str(onto.terms.get(tid, {}).get("name", tid))


def _organ_systems(onto: Ontology, tid: str) -> tuple[str, ...]:
    return tuple(sorted(onto.top_level(tid)))


def _compare_top_two(cands: Sequence[Candidate]) -> TopTwoComparison | None:
    if len(cands) < 2:
        return None
    a, b = cands[0], cands[1]
    ma = {m.patient_term for m in a.matched}
    mb = {m.patient_term for m in b.matched}
    return TopTwoComparison(
        first=a.disease_id,
        second=b.disease_id,
        shared_matches=tuple(sorted(ma & mb)),
        only_first=tuple(sorted(ma - mb)),
        only_second=tuple(sorted(mb - ma)),
        same_match_level=a.tied_with > 1 and a.tied_with == b.tied_with,
    )


def build_case_context(
    profile: Profile,
    rank_result: Mapping[str, Any],
    ann: Annotations,
    onto: Ontology,
    genes: Genes,
    ranker_cfg: Mapping[str, Any],
    red_flags: Iterable[tuple[str, str]] = (),
) -> CaseContext:
    """Snapshot the session. `rank_result` must be the exact dict the UI got from `rank()`."""
    ic = ann.ic

    def findings(terms: Iterable[str], status: str) -> tuple[Finding, ...]:
        canon = sorted({onto.canon(t) for t in terms})
        return tuple(Finding(t, _name(onto, t), status, _organ_systems(onto, t)) for t in canon)

    present = findings(profile.observed, "present")
    absent = findings(profile.excluded, "absent")
    unknown = findings(profile.unknown, "unknown")

    candidates: list[Candidate] = []
    for cand in rank_result.get("candidates", []) or []:
        dis = str(cand["disease_id"])
        exp = explain(profile, dis, ann, onto)
        matched = tuple(
            MatchedFinding(
                patient_term=m["patient"],
                patient_name=_name(onto, m["patient"]),
                disease_term=m["disease"],
                disease_name=_name(onto, m["disease"]),
                match="exact" if m["match"] == "exact" else "related",
                specificity=round(float(ic.get(m["patient"], 0.0)), 2),
            )
            for m in exp["matched"]
        )
        conflicting = tuple(
            ConflictFinding(c["term"], _name(onto, c["term"]), c["reason"]) for c in exp["conflicting"]
        )
        missing = tuple(
            MissingFinding(nr["term"], _name(onto, nr["term"]), round(float(nr["freq"]), 2))
            for nr in exp["not_recorded"]
        )
        gene_syms = tuple(g["symbol"] for g in genes.for_disease(dis)["genes"])
        candidates.append(
            Candidate(
                rank=int(cand["rank"]),
                disease_id=dis,
                name=str(cand.get("name", dis)),
                tied_with=int(cand.get("tied_with", 1)),
                matched=matched,
                conflicting=conflicting,
                not_recorded=missing,
                genes=gene_syms,
            )
        )

    systems: set[str] = set()
    for f in present + absent + unknown:
        systems.update(f.organ_systems)

    return CaseContext(
        present=present,
        absent=absent,
        unknown=unknown,
        abstain=bool(rank_result.get("abstain", False)),
        candidates=tuple(candidates),
        max_tied=max((c.tied_with for c in candidates), default=1),
        red_flags=tuple((str(k), str(v)) for k, v in red_flags),
        conflicts_lower_score=float(ranker_cfg.get("absent_penalty", 0.0)) > 0.0,
        top_two=_compare_top_two(candidates),
        organ_system_names=tuple(sorted((s, _name(onto, s)) for s in systems)),
    )
