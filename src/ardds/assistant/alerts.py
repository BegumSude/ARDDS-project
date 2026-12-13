"""Rule-based clinical alerts derived only from the CaseContext.

Every alert comes from an explicit rule over engine output or recorded red flags, so the same
session always yields the same alerts and they work with no LLM connected. The LLM may later
put them into prose, but it does not create alerts.

Wording rules: no diagnosis, no treatment, no test orders, no percentages or probabilities.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ardds.assistant.context import CaseContext

FREQUENT_THRESHOLD = 0.8  # HPOA reference frequency counted as "frequent"
MAX_LISTED = 3

LEVEL_ORDER = {"attention": 0, "caution": 1, "info": 2}

# Red-flag checklist reference (already cited in README); used as the source for red-flag alerts.
RED_FLAG_SOURCE_KEY = "ref:argo-delphi-2025"


@dataclass(frozen=True)
class Alert:
    code: str
    level: str  # "attention" | "caution" | "info"
    params: tuple[tuple[str, Any], ...]
    source_keys: tuple[str, ...]

    def p(self, key: str, default: Any = None) -> Any:
        return dict(self.params).get(key, default)


def _names(items: list[str]) -> str:
    shown = items[:MAX_LISTED]
    extra = len(items) - len(shown)
    return ", ".join(shown) + (f" (+{extra})" if extra > 0 else "")


def build_alerts(ctx: CaseContext) -> list[Alert]:
    alerts: list[Alert] = []
    top = ctx.candidates[0] if ctx.candidates else None

    if ctx.abstain:
        alerts.append(
            Alert(
                "insufficient_evidence",
                "caution",
                (("present", len(ctx.present)), ("needed", 2)),
                ("engine",),
            )
        )

    if ctx.red_flags:
        alerts.append(
            Alert(
                "red_flags_recorded",
                "attention",
                (
                    ("n", len(ctx.red_flags)),
                    ("keys", tuple(k for k, _l in ctx.red_flags)),
                    ("labels", tuple(lbl for _k, lbl in ctx.red_flags)),
                ),
                (RED_FLAG_SOURCE_KEY,),
            )
        )
        keys = {k for k, _l in ctx.red_flags}
        present_systems = [set(f.organ_systems) for f in ctx.present]
        if "rf_multisystem" in keys and ctx.present:
            common = set.intersection(*present_systems) if present_systems else set()
            union = set().union(*present_systems)
            if len(union) <= 1 or common == union:
                alerts.append(Alert("multisystem_flag_single_system", "info", (), (RED_FLAG_SOURCE_KEY, "hpo")))

    conflicted = [c for c in ctx.candidates if c.conflicting]
    if conflicted:
        rows = tuple(
            (c.rank, c.name, tuple(x.name for x in c.conflicting)) for c in conflicted
        )
        alerts.append(
            Alert(
                "conflicts_in_candidates",
                "attention",
                (("rows", rows), ("score_effect", ctx.conflicts_lower_score)),
                tuple(f"hpoa:{c.disease_id}" for c in conflicted),
            )
        )

    if ctx.max_tied > 1 and not ctx.abstain:
        alerts.append(Alert("shared_match_level", "caution", (("n", ctx.max_tied),), ("engine",)))

    if top is not None:
        exact = [m for m in top.matched if m.match == "exact"]
        if top.matched and not exact:
            alerts.append(
                Alert("related_only_top", "info", (("disease", top.name),), (f"hpoa:{top.disease_id}", "hpo"))
            )

        # Combination: the top candidate is matched by findings that sit in different HPO
        # organ-system branches (a finding can belong to more than one branch).
        system_of = {f.term_id: tuple(f.organ_systems) for f in ctx.present}
        sys_names = dict(ctx.organ_system_names)
        matched_terms = sorted({m.patient_term for m in top.matched})
        branch_sets = {system_of.get(t, ()) for t in matched_terms}
        union = {s for t in matched_terms for s in system_of.get(t, ())}
        if len(matched_terms) >= 2 and len(union) >= 2 and len(branch_sets) >= 2:
            names = {m.patient_term: m.patient_name for m in top.matched}
            parts = tuple(
                (names[t], tuple(sys_names.get(s, s) for s in system_of.get(t, ()))) for t in matched_terms
            )
            alerts.append(
                Alert(
                    "multisystem_combination",
                    "info",
                    (("disease", top.name), ("parts", parts)),
                    (f"hpoa:{top.disease_id}", "hpo"),
                )
            )

        frequent = [x for x in top.not_recorded if x.freq >= FREQUENT_THRESHOLD]
        if frequent:
            alerts.append(
                Alert(
                    "frequent_not_recorded",
                    "info",
                    (("disease", top.name), ("terms", tuple(x.name for x in frequent))),
                    (f"hpoa:{top.disease_id}",),
                )
            )

    if ctx.unknown:
        alerts.append(
            Alert("unknown_not_evidence", "info", (("terms", tuple(f.name for f in ctx.unknown)),), ("engine",))
        )

    if not ctx.abstain and not ctx.absent:
        alerts.append(Alert("no_absent_recorded", "info", (), ("engine",)))

    alerts.sort(key=lambda a: LEVEL_ORDER.get(a.level, 9))
    return alerts


_TEXT: dict[str, dict[str, tuple[str, str]]] = {
    "EN": {
        "insufficient_evidence": (
            "Insufficient phenotype evidence",
            "The profile has {present} present finding(s); ranking starts at {needed}. Absent and unknown findings do not count toward this minimum.",
        ),
        "red_flags_recorded": (
            "{n} red flag(s) recorded",
            "{labels}. Red flags are clinician notes from the Argo Delphi 2025 checklist; they do not change the candidate ranking.",
        ),
        "multisystem_flag_single_system": (
            "Multi-system flag vs. recorded findings",
            "The multi-system red flag is checked, but the present findings fall within one organ system. Findings from the other involved systems are not yet in the profile.",
        ),
        "conflicts_in_candidates": (
            "Conflicting findings in candidates",
            "{rows}. {effect}",
        ),
        "shared_match_level": (
            "Candidates share a match level",
            "Up to {n} diseases reach the same match level as the candidates shown; order within that level follows OMIM number only. More specific findings help separate them.",
        ),
        "related_only_top": (
            "Top candidate matched only through related terms",
            "None of the findings matching {disease} is the exact annotated HPO term; all links go through broader or narrower terms in the hierarchy.",
        ),
        "multisystem_combination": (
            "Multi-system combination",
            "{disease} is matched by findings in different HPO organ-system branches: {parts}.",
        ),
        "frequent_not_recorded": (
            "Frequent features not yet recorded",
            "HPOA lists these as frequent in {disease} but they are not in the profile: {terms}. Recording them as present, absent or unknown makes the comparison more informative.",
        ),
        "unknown_not_evidence": (
            "Unknown is not absent",
            "{terms}: marked unknown, so they count neither for nor against any candidate.",
        ),
        "no_absent_recorded": (
            "No absent findings recorded",
            "Findings checked and not found can be marked absent; they then appear as conflicts where a candidate usually has them.",
        ),
        "_effect_free": "In the current configuration conflicts are shown for review and do not lower the score.",
        "_effect_pen": "Conflicts lower the score in the current configuration.",
    },
    "TR": {
        "insufficient_evidence": (
            "Yetersiz fenotip kanıtı",
            "Profilde {present} \"var\" bulgu bulunuyor; sıralama {needed} bulguda başlar. \"Yok\" ve \"bilinmiyor\" bulgular bu sayıya dahil değildir.",
        ),
        "red_flags_recorded": (
            "{n} kırmızı bayrak işaretli",
            "{labels}. Kırmızı bayraklar Argo Delphi 2025 listesinden hekim notlarıdır; aday sıralamasını değiştirmez.",
        ),
        "multisystem_flag_single_system": (
            "Çoklu sistem bayrağı ve kayıtlı bulgular",
            "Çoklu sistem tutulumu bayrağı işaretli, ancak \"var\" bulgular tek bir organ sistemine ait. Diğer tutulan sistemlerin bulguları henüz profilde yok.",
        ),
        "conflicts_in_candidates": (
            "Adaylarda çelişen bulgular",
            "{rows}. {effect}",
        ),
        "shared_match_level": (
            "Adaylar aynı eşleşme düzeyinde",
            "Gösterilen adaylarla aynı eşleşme düzeyine en çok {n} hastalık ulaşıyor; bu düzeyde sıra yalnız OMIM numarasına göredir. Daha özgül bulgular ayırmaya yardım eder.",
        ),
        "related_only_top": (
            "İlk aday yalnız ilişkili terimlerle eşleşiyor",
            "{disease} ile eşleşen bulguların hiçbiri anotasyondaki HPO teriminin aynısı değil; tüm bağlantılar hiyerarşideki daha genel veya daha özel terimler üzerinden.",
        ),
        "multisystem_combination": (
            "Çoklu sistem birlikteliği",
            "{disease}, farklı HPO organ sistemi dallarındaki bulgularla eşleşiyor: {parts}.",
        ),
        "frequent_not_recorded": (
            "Sık görülen ama kaydedilmemiş özellikler",
            "HPOA bunları {disease} için sık olarak listeliyor ancak profilde yoklar: {terms}. Bunları var, yok veya bilinmiyor olarak kaydetmek karşılaştırmayı daha bilgilendirici yapar.",
        ),
        "unknown_not_evidence": (
            "Bilinmiyor, yok demek değildir",
            "{terms}: bilinmiyor olarak işaretli; hiçbir aday lehine veya aleyhine sayılmaz.",
        ),
        "no_absent_recorded": (
            "\"Yok\" bulgu kaydedilmedi",
            "Bakılıp bulunmayan bulgular \"yok\" olarak işaretlenebilir; bir adayda genellikle görülüyorsa çelişen bulgu olarak gösterilir.",
        ),
        "_effect_free": "Mevcut ayarda çelişkiler inceleme için gösterilir ve skoru düşürmez.",
        "_effect_pen": "Mevcut ayarda çelişkiler skoru düşürür.",
    },
}


def render_alert(
    alert: Alert, lang: str = "EN", red_flag_labels: dict[str, str] | None = None
) -> tuple[str, str]:
    """Return (title, body) in the requested language.

    `red_flag_labels` maps checklist keys to labels in `lang`; English labels are used otherwise.
    """
    texts = _TEXT.get(lang, _TEXT["EN"])
    title, body = texts[alert.code]
    fmt: dict[str, Any] = dict(alert.params)
    if alert.code == "red_flags_recorded":
        labels = [
            (red_flag_labels or {}).get(k, lbl) for k, lbl in zip(fmt["keys"], fmt["labels"])
        ]
        fmt["labels"] = "; ".join(labels)
    elif alert.code == "conflicts_in_candidates":
        fmt["rows"] = "; ".join(f"#{r} {name}: {_names(list(terms))}" for r, name, terms in fmt["rows"])
        fmt["effect"] = texts["_effect_pen"] if fmt.get("score_effect") else texts["_effect_free"]
    elif alert.code == "multisystem_combination":
        fmt["parts"] = "; ".join(f"{finding} ({', '.join(systems)})" for finding, systems in fmt["parts"])
    elif alert.code in ("frequent_not_recorded", "unknown_not_evidence"):
        fmt["terms"] = _names(list(fmt["terms"]))
    return title.format(**fmt), body.format(**fmt)
