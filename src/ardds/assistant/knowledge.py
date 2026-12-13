"""Structured retrieval over the knowledge sources ARDDS already ships with.

No vector store is needed: every question is about one session, so retrieval is keyed by the
identifiers in that session (patient HPO terms, candidate OMIM diseases) plus any HP:/OMIM:
identifiers the physician types. Each retrieved item becomes a numbered Source [S1], [S2], ...
that the model must cite; the validator later drops any citation that was not retrieved.

Sources
- ARDDS engine output and frozen ranker config (the source of truth for the ranking)
- HPO hp.obo: term names and definitions
- HPOA phenotype.hpoa: per-annotation frequency, reference (PMID/OMIM) and evidence code
- Phenopacket Store summary TSV (optional, read-only): published individuals per disease
- Literature already cited by the project (HPO 2024, Phenopacket Store 2025, Argo Delphi 2025)
"""

from __future__ import annotations

import csv
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from ardds.annotations import Annotations
from ardds.assistant.alerts import RED_FLAG_SOURCE_KEY
from ardds.assistant.context import CaseContext
from ardds.ontology import Ontology

HP_RE = re.compile(r"\bHP:\d{7}\b")
OMIM_RE = re.compile(r"\bOMIM:\d{6}\b")
RED_FLAG_WORDS = ("red flag", "red-flag", "kırmızı bayrak", "kirmizi bayrak", "bayrak")

EVIDENCE_CODES = {
    "PCS": "published clinical study",
    "TAS": "traceable author statement",
    "IEA": "inferred from electronic annotation",
}

# Works the project already cites in README.md. Content states only what ARDDS uses them for.
REFERENCES: dict[str, dict[str, str]] = {
    RED_FLAG_SOURCE_KEY: {
        "title": "Argo Delphi consensus on red flags for rare disease diagnosis",
        "citation": "Limongelli G, et al. Sci Rep. 2025;15:39411.",
        "content": (
            "ARDDS adapts its six-item red-flag checklist from this consensus statement: multi-system "
            "involvement; family history or consanguinity; early-onset or severe developmental delay or "
            "regression; unexplained treatment failure or atypical course; dysmorphic features or congenital "
            "anomalies; recurrent unexplained episodes or hospitalisations. In ARDDS the checklist records "
            "clinician notes only and is not used in ranking."
        ),
    },
    "ref:hpo-2024": {
        "title": "The Human Phenotype Ontology in 2024",
        "citation": "Gargano MA, et al. Nucleic Acids Res. 2024;52(D1):D1333-D1346.",
        "content": "Describes HPO, the ontology and disease annotations (HPOA) that ARDDS uses.",
    },
    "ref:phenopacket-store": {
        "title": "A corpus of GA4GH phenopackets",
        "citation": "Danis D, et al. HGG Adv. 2025;6(1):100371.",
        "content": "Describes Phenopacket Store, the case collection used to evaluate ARDDS.",
    },
}


@dataclass(frozen=True)
class Source:
    sid: str  # "S1", "S2", ...
    key: str  # stable key, e.g. "hpoa:OMIM:230650"
    title: str
    citation: str
    content: str


@dataclass(frozen=True)
class _Annot:
    term: str
    qualifier: str
    frequency: str
    reference: str
    evidence: str


class KnowledgeBase:
    """Read-only indices; holds no patient data, so one instance can serve every session."""

    def __init__(
        self,
        onto: Ontology,
        ann: Annotations,
        hpoa_path: Path,
        versions: Mapping[str, Any],
        ranker_cfg: Mapping[str, Any],
        phenopacket_summary: Path | None = None,
    ) -> None:
        self._onto = onto
        self._ann = ann
        self._hpoa_path = Path(hpoa_path)
        self._release = str(versions.get("release") or "unknown")
        self._cfg = dict(ranker_cfg)
        self._pps_path = Path(phenopacket_summary) if phenopacket_summary else None
        self._hpoa_index: dict[str, list[_Annot]] | None = None
        self._pps_index: dict[str, tuple[int, tuple[str, ...]]] | None = None

    # ---------- indices (built lazily, only when the assistant is used) ----------

    def _hpoa(self) -> dict[str, list[_Annot]]:
        if self._hpoa_index is None:
            index: dict[str, list[_Annot]] = defaultdict(list)
            with self._hpoa_path.open("r", encoding="utf-8") as f:
                header: list[str] | None = None
                for line in f:
                    if line.startswith("#"):
                        continue
                    parts = line.rstrip("\r\n").split("\t")
                    if header is None:
                        header = parts
                        col = {n: i for i, n in enumerate(header)}
                        continue
                    if len(parts) < len(header) or not parts[col["database_id"]].startswith("OMIM:"):
                        continue
                    if parts[col["aspect"]].strip() != "P":
                        continue
                    index[parts[col["database_id"]].strip()].append(
                        _Annot(
                            term=self._onto.canon(parts[col["hpo_id"]].strip()),
                            qualifier=parts[col["qualifier"]].strip().upper(),
                            frequency=parts[col["frequency"]].strip(),
                            reference=parts[col["reference"]].strip(),
                            evidence=parts[col["evidence"]].strip(),
                        )
                    )
            self._hpoa_index = dict(index)
        return self._hpoa_index

    def _pps(self) -> dict[str, tuple[int, tuple[str, ...]]]:
        if self._pps_index is None:
            counts: dict[str, int] = defaultdict(int)
            pmids: dict[str, set[str]] = defaultdict(set)
            if self._pps_path is not None and self._pps_path.is_file():
                with self._pps_path.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f, delimiter="\t"):
                        dis = (row.get("disease_id") or "").strip()
                        if not dis.startswith("OMIM:"):
                            continue
                        counts[dis] += 1
                        pm = (row.get("PMID") or "").strip()
                        if pm.startswith("PMID:"):
                            pmids[dis].add(pm)
            self._pps_index = {d: (n, tuple(sorted(pmids[d]))) for d, n in counts.items()}
        return self._pps_index

    @property
    def phenopacket_available(self) -> bool:
        return self._pps_path is not None and self._pps_path.is_file()

    # ---------- source builders ----------

    def _name(self, tid: str) -> str:
        return str(self._onto.terms.get(tid, {}).get("name", tid))

    def _engine_source(self, ctx: CaseContext) -> tuple[str, str, str, str]:
        c = self._cfg
        lines = [
            "Method C2: every OMIM disease is scored by the information content (IC) of the HPO terms it "
            "shares with the patient's PRESENT findings after propagating each term to its ancestors. "
            "More specific shared terms (higher IC) add more.",
            f"Frozen config: use_frequency={c.get('use_frequency')}, absent_penalty={c.get('absent_penalty')}, "
            f"normalize={c.get('normalize')}.",
            "Absent findings never add to a score; with absent_penalty=0.0 they also do not subtract, they are "
            "shown as conflicts for review. Unknown findings are ignored for scoring and never count as conflicts.",
            "Fewer than 2 present findings: no ranking ('Insufficient phenotype evidence'). At most 5 candidates "
            "are shown. Diseases with the same score are ordered by OMIM number, which carries no meaning.",
            "ARDDS does not diagnose, does not show probabilities and does not recommend tests.",
            f"Evidence codes in HPOA: " + "; ".join(f"{k} = {v}" for k, v in EVIDENCE_CODES.items()) + ".",
        ]
        if ctx.abstain:
            lines.append(f"This session: abstained; {len(ctx.present)} present finding(s) recorded.")
        else:
            lines.append(f"This session: {len(ctx.candidates)} candidates; largest shared match level = {ctx.max_tied}.")
        return ("engine", "ARDDS ranking engine output", "ARDDS C2 ranker, config/ranker.json", "\n".join(lines))

    def _hpo_source(self, ctx: CaseContext, extra_terms: list[str]) -> tuple[str, str, str, str] | None:
        terms: list[str] = []
        for f in ctx.present + ctx.absent + ctx.unknown:
            terms.append(f.term_id)
        for c in ctx.candidates[:2]:
            for m in c.matched:
                terms.append(m.disease_term)
        terms.extend(extra_terms)
        seen: set[str] = set()
        lines: list[str] = []
        for t in terms:
            if t in seen or t not in self._onto.terms:
                continue
            seen.add(t)
            info = self._onto.terms[t]
            definition = info.get("definition") or "no definition in hp.obo"
            lines.append(f"{t} {info.get('name', t)}: {definition}")
        if not lines:
            return None
        cit = f"Human Phenotype Ontology, hp.obo {self._release}; {REFERENCES['ref:hpo-2024']['citation']}"
        return ("hpo", "HPO term definitions", cit, "\n".join(lines))

    def _hpoa_source(self, dis: str, focus_terms: list[str], max_lines: int = 18) -> tuple[str, str, str, str] | None:
        rows = self._hpoa().get(dis)
        if not rows:
            return None
        by_term: dict[str, list[_Annot]] = defaultdict(list)
        for r in rows:
            by_term[r.term].append(r)
        name = self._ann.names.get(dis, dis)
        prof = self._ann.profiles.get(dis, {})
        lines = [f"{dis} {name}: {len(prof)} positive phenotype annotations; {len(self._ann.negated.get(dis, ()))} NOT annotations."]
        ordered = [t for t in focus_terms if t in by_term]
        ordered += sorted(
            (t for t in by_term if t not in ordered),
            key=lambda t: (-float(prof.get(t, {}).get("freq", 0.0)), t),
        )
        for t in ordered[:max_lines]:
            anns = by_term[t]
            neg = any(a.qualifier == "NOT" for a in anns)
            freqs = sorted({a.frequency for a in anns if a.frequency}) or ["not given"]
            refs = sorted({ref for a in anns for ref in a.reference.split(";") if ref})
            evs = sorted({a.evidence for a in anns if a.evidence})
            lines.append(
                f"{'NOT ' if neg else ''}{t} {self._name(t)} | frequency: {', '.join(freqs)} | "
                f"reference: {', '.join(refs[:4]) or 'none'} | evidence: {', '.join(evs) or 'none'}"
            )
        cit = f"HPO phenotype.hpoa {self._release}, {dis}; {REFERENCES['ref:hpo-2024']['citation']}"
        return (f"hpoa:{dis}", f"HPOA annotations for {name}", cit, "\n".join(lines))

    def _pps_source(self, dis: str) -> tuple[str, str, str, str] | None:
        if not self.phenopacket_available:
            return None
        n, pmids = self._pps().get(dis, (0, ()))
        name = self._ann.names.get(dis, dis)
        if n == 0:
            content = f"{dis} {name}: no individuals in Phenopacket Store 0.1.27."
        else:
            shown = ", ".join(pmids[:6]) + (f" and {len(pmids) - 6} more" if len(pmids) > 6 else "")
            content = f"{dis} {name}: {n} published individual(s) in Phenopacket Store 0.1.27, from {shown}."
        return (f"pps:{dis}", f"Phenopacket Store cases for {name}", f"GA4GH Phenopacket Store 0.1.27; {REFERENCES['ref:phenopacket-store']['citation']}", content)

    # ---------- public ----------

    def retrieve(self, ctx: CaseContext, question: str = "", include_red_flags: bool = False) -> list[Source]:
        """Collect numbered sources for this session and question."""
        q = question or ""
        q_hp = [t for t in HP_RE.findall(q)]
        q_omim = [d for d in OMIM_RE.findall(q) if d not in {c.disease_id for c in ctx.candidates}]

        raw: list[tuple[str, str, str, str]] = [self._engine_source(ctx)]
        hpo = self._hpo_source(ctx, [self._onto.canon(t) for t in q_hp])
        if hpo:
            raw.append(hpo)
        for cand in ctx.candidates:
            focus = [m.disease_term for m in cand.matched] + [x.term_id for x in cand.conflicting]
            focus += [x.term_id for x in cand.not_recorded]
            src = self._hpoa_source(cand.disease_id, focus)
            if src:
                raw.append(src)
            pps = self._pps_source(cand.disease_id)
            if pps:
                raw.append(pps)
        for dis in q_omim[:2]:  # a disease the physician asks about that is not on the list
            src = self._hpoa_source(dis, [f.term_id for f in ctx.present])
            if src:
                raw.append(src)
        wants_flags = include_red_flags or any(w in q.lower() for w in RED_FLAG_WORDS)
        if ctx.red_flags or wants_flags:
            ref = REFERENCES[RED_FLAG_SOURCE_KEY]
            raw.append((RED_FLAG_SOURCE_KEY, ref["title"], ref["citation"], ref["content"]))

        return [Source(f"S{i}", key, title, cit, content) for i, (key, title, cit, content) in enumerate(raw, start=1)]
