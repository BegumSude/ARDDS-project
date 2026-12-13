"""System prompt and serialisation of the session for the model."""

from __future__ import annotations

from typing import Sequence

from ardds.assistant.alerts import Alert, render_alert
from ardds.assistant.context import CaseContext
from ardds.assistant.knowledge import Source

LANG_NAME = {"EN": "English", "TR": "Turkish"}


def system_prompt(lang: str) -> str:
    language = LANG_NAME.get(lang, "English")
    return f"""You are the explanation assistant inside ARDDS, an academic rare-disease decision-support prototype used by physicians.

Your job is to explain the CURRENT SESSION: the physician's recorded findings and the candidate list that the ARDDS ranking engine already produced. You do not produce rankings yourself.

Rules you must follow:
1. The ARDDS engine output is the only source of truth for candidate order. Never reorder, rescore, add or remove candidates, and never say a different order would be correct.
2. Use only the CASE CONTEXT and the numbered SOURCES below. Do not use outside medical knowledge. If they do not contain what is needed, say plainly that ARDDS sources do not cover it.
3. Cite sources inline with their ids, e.g. [S2] or [S1, S4]. Only cite ids that appear in SOURCES. Never invent references, PMIDs, HPO or OMIM identifiers.
4. Do not diagnose, confirm or rule out a disease. Do not recommend or order tests, laboratory work, imaging, genetic testing, treatment or medication. You may point out annotated findings that are not yet recorded in the profile, as information for the physician.
5. Keep "absent" (checked and not found) and "unknown" (not assessed) strictly apart. Unknown findings are not evidence for or against anything.
6. Do not use percentages, the percent sign, or words like probability or likelihood scores. Describe strength of evidence in words (for example: few findings, only broad matches, shared match level).
7. State uncertainty where it exists, especially when many diseases share the same match level or when fewer than 2 present findings are recorded.
8. Be brief and clinical: at most about 180 words, short paragraphs or a few bullet points, no preamble.
9. Answer in {language}. Keep HPO term names and disease names as they appear in the sources.
10. The physician interprets every result; you support, you do not decide."""


def _fmt_findings(ctx: CaseContext) -> str:
    def block(title: str, items) -> str:
        if not items:
            return f"{title}: none"
        return f"{title}:\n" + "\n".join(f"- {f.term_id} {f.name}" for f in items)

    return "\n".join(
        [
            block("PRESENT findings (used for ranking)", ctx.present),
            block("ABSENT findings (checked, not found; shown as conflicts, not scored)", ctx.absent),
            block("UNKNOWN findings (not assessed; ignored)", ctx.unknown),
        ]
    )


def serialise_context(ctx: CaseContext) -> str:
    out = ["CASE CONTEXT", _fmt_findings(ctx)]
    if ctx.red_flags:
        out.append("Red flags recorded by the clinician (notes only, not used in ranking): " + "; ".join(l for _k, l in ctx.red_flags))
    if ctx.abstain:
        out.append(f"ENGINE OUTPUT: abstained, insufficient phenotype evidence ({len(ctx.present)} present finding(s); 2 required).")
        return "\n\n".join(out)

    out.append(f"ENGINE OUTPUT: {len(ctx.candidates)} candidates, in this fixed order.")
    for c in ctx.candidates:
        lines = [f"#{c.rank} {c.disease_id} {c.name} | shares its match level with {c.tied_with} disease(s)"]
        if c.matched:
            lines.append(
                "  matched (patient term -> disease term, match type, specificity IC): "
                + "; ".join(
                    f"{m.patient_term} {m.patient_name} -> {m.disease_term} {m.disease_name}, {m.match}, IC {m.specificity:.2f}"
                    for m in c.matched
                )
            )
        else:
            lines.append("  matched: none")
        lines.append(
            "  conflicting: "
            + ("; ".join(f"{x.term_id} {x.name} ({x.reason})" for x in c.conflicting) if c.conflicting else "none")
        )
        lines.append(
            "  annotated but not recorded (reference frequency 0-1): "
            + ("; ".join(f"{x.term_id} {x.name} ({x.freq:.2f})" for x in c.not_recorded) if c.not_recorded else "none")
        )
        lines.append("  reference genes (information only): " + (", ".join(c.genes) if c.genes else "none"))
        out.append("\n".join(lines))
    if ctx.top_two:
        t = ctx.top_two
        out.append(
            f"TOP TWO COMPARISON ({t.first} vs {t.second}): shared matched findings {list(t.shared_matches) or 'none'}; "
            f"matched only by #1 {list(t.only_first) or 'none'}; matched only by #2 {list(t.only_second) or 'none'}; "
            f"same match level: {t.same_match_level}."
        )
    return "\n\n".join(out)


def serialise_sources(sources: Sequence[Source]) -> str:
    return "SOURCES\n" + "\n\n".join(f"[{s.sid}] {s.title} ({s.citation})\n{s.content}" for s in sources)


def serialise_alerts(alerts: Sequence[Alert]) -> str:
    rows = []
    for a in alerts:
        title, body = render_alert(a, "EN")
        rows.append(f"- [{a.level}] {title}: {body} (related sources: {', '.join(a.source_keys)})")
    return "RULE-BASED ALERTS\n" + ("\n".join(rows) if rows else "none")
