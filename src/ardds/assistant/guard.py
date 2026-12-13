"""Safety checks around the LLM: what may be asked, and what may be shown.

Before the call: questions about treatment, test orders or a definitive diagnosis, and questions
containing identifiable data, are answered with a fixed refusal and never sent to the provider.

After the call: citations that were not retrieved and identifiers that appear in no source are
removed, and answers with percentages or probability language are blocked (product rule R8).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Sequence

from ardds.assistant.knowledge import Source

# ---------- question scope ----------

_TREATMENT = re.compile(
    r"\b(treat|treatment|treatments|therapy|therapies|drug|drugs|medication|medications|medicine|dose|dosage|"
    r"prescri\w*|enzyme replacement|transplant\w*)\b"
    r"|tedavi|ilaç|ilac|doz\b|dozu|reçete|recete|terapi",
    re.IGNORECASE,
)
_TEST_ORDER = re.compile(
    r"\b(which|what|should i|order|recommend\w*|request)\b[^.?!]{0,30}\b(test|tests|testing|panel|sequencing|"
    r"exome|genome|biopsy|assay|imaging|mri|ct scan)\b"
    r"|hangi test|test iste|test öner|test oner|tetkik|testi yap|test yap",
    re.IGNORECASE,
)
_DIAGNOSIS = re.compile(
    r"what is the diagnosis|what's the diagnosis|does (the|this|my) patient have|confirm (the |a )?diagnosis|"
    r"make (a|the) diagnosis|diagnose (him|her|the patient|this patient)|"
    r"tanı(sı)? (nedir|ne)\b|tanıyı koy|tanı koy|teşhis",
    re.IGNORECASE,
)
_IDENTIFIABLE = re.compile(
    r"\b\d{11}\b"  # Turkish national ID length
    r"|[\w.+-]+@[\w-]+\.[\w.]+"  # e-mail
    r"|\+?\d[\d\s-]{9,}\d"  # phone-like
    r"|\b(mrn|medical record number|protokol no|dosya no)\b",
    re.IGNORECASE,
)

MAX_QUESTION_CHARS = 600


def classify_question(question: str) -> str:
    """Return 'ok' or the reason the question is not sent to the model."""
    q = (question or "").strip()
    if not q:
        return "empty"
    if len(q) > MAX_QUESTION_CHARS:
        return "too_long"
    if _IDENTIFIABLE.search(q):
        return "identifiable_data"
    if _TREATMENT.search(q):
        return "treatment"
    if _TEST_ORDER.search(q):
        return "test_order"
    if _DIAGNOSIS.search(q):
        return "diagnosis"
    return "ok"


REFUSALS: dict[str, dict[str, str]] = {
    "EN": {
        "empty": "Please type a question about the current session.",
        "too_long": "Please keep the question shorter (under 600 characters).",
        "identifiable_data": "The question seems to contain identifiable patient data (ID, phone, e-mail or record number). "
        "It was not sent. Please remove it and ask again.",
        "treatment": "ARDDS does not give treatment or medication advice. I can explain the candidate list, "
        "the findings behind it and what is still unrecorded.",
        "test_order": "ARDDS does not recommend or order tests. I can show which annotated findings are not yet "
        "recorded for a candidate, so you can decide what to assess.",
        "diagnosis": "ARDDS does not make or confirm a diagnosis. I can explain why each candidate is listed and "
        "how strong the phenotype evidence is.",
    },
    "TR": {
        "empty": "Lütfen mevcut oturumla ilgili bir soru yazın.",
        "too_long": "Lütfen soruyu kısaltın (600 karakterden az).",
        "identifiable_data": "Soru kimliği belirlenebilir hasta verisi (kimlik no, telefon, e-posta veya dosya no) içeriyor "
        "gibi görünüyor. Gönderilmedi. Lütfen bu bilgiyi çıkarıp tekrar sorun.",
        "treatment": "ARDDS tedavi veya ilaç önerisi vermez. Aday listesini, arkasındaki bulguları ve henüz "
        "kaydedilmemiş bulguları açıklayabilirim.",
        "test_order": "ARDDS test önermez veya istemez. Bir aday için henüz kaydedilmemiş anotasyonlu bulguları "
        "gösterebilirim; neyin değerlendirileceğine siz karar verirsiniz.",
        "diagnosis": "ARDDS tanı koymaz veya doğrulamaz. Her adayın neden listelendiğini ve fenotip kanıtının "
        "ne kadar güçlü olduğunu açıklayabilirim.",
    },
}

# ---------- answer validation ----------

_CITE_RE = re.compile(r"\[(S\d+(?:\s*,\s*S\d+)*)\]")
_ID_RE = re.compile(r"\b(?:HP:\d{7}|OMIM:\d{6}|ORPHA:\d+|PMID:\d+)\b")
_R8_RE = re.compile(r"%|\bpercent\w*\b|\bprobabilit\w*\b|olasılık|olasilik|yüzde|yuzde", re.IGNORECASE)


@dataclass(frozen=True)
class ValidatedAnswer:
    text: str
    cited: tuple[str, ...]  # source ids actually cited and retrieved, in first-use order
    warnings: tuple[str, ...]  # codes: fabricated_citation, unverified_identifier, uncited
    blocked: bool  # True when the text must not be shown (R8)


def _allowed_identifiers(sources: Sequence[Source], known: Iterable[str]) -> set[str]:
    allowed = set(known)
    for s in sources:
        allowed.update(_ID_RE.findall(s.content))
        allowed.update(_ID_RE.findall(s.citation))
        allowed.update(_ID_RE.findall(s.key))
    return allowed


def validate_answer(text: str, sources: Sequence[Source], known_ids: Iterable[str]) -> ValidatedAnswer:
    if _R8_RE.search(text or ""):
        return ValidatedAnswer("", (), ("probability_language",), True)

    valid_sids = {s.sid for s in sources}
    warnings: list[str] = []
    cited: list[str] = []

    def fix_cite(m: re.Match[str]) -> str:
        ids = [x.strip() for x in m.group(1).split(",")]
        good = [x for x in ids if x in valid_sids]
        if len(good) < len(ids) and "fabricated_citation" not in warnings:
            warnings.append("fabricated_citation")
        for g in good:
            if g not in cited:
                cited.append(g)
        return f"[{', '.join(good)}]" if good else ""

    out = _CITE_RE.sub(fix_cite, text)

    allowed = _allowed_identifiers(sources, known_ids)

    def fix_id(m: re.Match[str]) -> str:
        if m.group(0) in allowed:
            return m.group(0)
        if "unverified_identifier" not in warnings:
            warnings.append("unverified_identifier")
        return "[unverified ID removed]"

    out = _ID_RE.sub(fix_id, out)
    if not cited:
        warnings.append("uncited")
    return ValidatedAnswer(re.sub(r"[ \t]+\n", "\n", out).strip(), tuple(cited), tuple(warnings), False)
