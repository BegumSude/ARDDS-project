"""ARDDS local Streamlit prototype (U7 input screen + U8 results panel).

Clinical UI layer only. Search, profile, ranking and explanation logic live in `ardds.*`
and are called here exactly as before; this file decides how their output is presented.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import Any

import streamlit as st

from ardds import __version__
from ardds.annotations import Annotations, load_hpoa
from ardds.common_findings import BY_ID, COMMON_FINDINGS, fold, match_common
from ardds.explain import explain
from ardds.genes import Genes, load_genes
from ardds.ontology import Ontology, load_ontology
from ardds.profile import Profile
from ardds.rank import load_config, rank
from ardds.semantic import SemanticIndex, hybrid_search, load_semantic_index
from ardds.assistant.config import load_ai_config
from ardds.assistant.context import build_case_context
from ardds.assistant.knowledge import KnowledgeBase
from ardds.assistant.providers import build_provider
from ardds.assistant.service import AssistantService

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assistant_panel import TEXT as AI_TEXT, render_assistant_panel, reset_assistant_state  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"
CSS_PATH = Path(__file__).resolve().parent / "styles.css"
DOTENV_PATH = ROOT / ".env"
DEFAULT_PHENOPACKET_SUMMARY = ROOT.parent / "0.1.27" / "phenopacket_store.summary.tsv"

DISCLAIMER_TOP = "Not a diagnosis · Research use only"
NOT_EXCLUDED_NOTE = "A disease not listed is not excluded."

RED_FLAG_ITEMS: tuple[tuple[str, str, str], ...] = (
    (
        "rf_multisystem",
        "Multi-system involvement (2 or more unrelated organ systems)",
        "Çoklu sistem tutulumu (birbiriyle ilişkisiz 2 veya daha fazla organ sistemi)",
    ),
    (
        "rf_family",
        "Family history of similar findings or consanguinity",
        "Benzer bulgular için aile öyküsü veya akraba evliliği",
    ),
    (
        "rf_developmental",
        "Early-onset or severe developmental delay / regression",
        "Erken başlangıçlı veya ağır gelişimsel gecikme / gerileme",
    ),
    (
        "rf_atypical",
        "Unexplained treatment failure or atypical clinical course",
        "Açıklanamayan tedavi yanıtsızlığı veya atipik klinik seyir",
    ),
    (
        "rf_dysmorphic",
        "Dysmorphic features or congenital anomalies",
        "Dismorfik bulgular veya doğumsal anomaliler",
    ),
    (
        "rf_recurrent",
        "Recurrent unexplained episodes or hospitalizations",
        "Tekrarlayan açıklanamayan ataklar veya hastane yatışları",
    ),
)

STATUS_OPTIONS = ("present", "absent", "unknown")
SEX_OPTIONS = ("Not specified", "Female", "Male", "Other")

# Demo profile (development-split case family, never test split): GM1-gangliosidosis type III.
EXAMPLE_PROFILE: tuple[tuple[str, str], ...] = (
    ("HP:0000926", "present"),  # Platyspondyly
    ("HP:0001256", "present"),  # Mild intellectual disability
    ("HP:0010729", "present"),  # Cherry red spot of the macula
    ("HP:0001744", "absent"),  # Splenomegaly
)

# How many items each candidate card previews before the full evidence panel.
PREVIEW_MATCHED = 4
PREVIEW_MISSING = 3

UI_TEXT: dict[str, dict[str, str]] = {
    "EN": {
        "disclaimer_top": DISCLAIMER_TOP,
        "disclaimer_sub": "Supports differential thinking for rare diseases; the clinical decision stays with the physician.",
        "not_excluded": NOT_EXCLUDED_NOTE,
        "tie_warning": (
            "Up to {n} diseases share the same match level as the candidates shown. "
            "Within a shared level, order is by OMIM number only and carries no meaning. "
            "Add more specific findings to separate them."
        ),
        "tie_badge": "shared level with {n} diseases",
        "brand_tag": "Clinical decision support · Research prototype",
        "title": "Rare Disease Differential Support",
        "subtitle": "Add findings on the left. The candidate list on the right updates at once.",
        "lang_button": "Türkçe",
        "howto_title": "How to use (3 steps)",
        "howto_body": (
            "1. **Add findings:** type an English finding (e.g. *seizure*) or a Turkish common finding "
            "(e.g. *nöbet*), or pick one from the common findings list.\n"
            "2. **Mark each finding:** present, absent (checked and not found) or unknown.\n"
            "3. **Read the candidates:** open a card to see why a disease is listed. "
            "At least 2 present findings are needed.\n\n"
            "Guide: `quickstart/ARAYUZ_KULLANIM_KILAVUZU.md` · Glossary: `quickstart/TERIMLER_SOZLUGU.md`"
        ),
        "sb_patient": "Patient information",
        "sb_patient_note": "Optional. Recorded for context; not used in ranking.",
        "sb_title": "Quick start",
        "btn_example": "Load example case",
        "example_help": "Fills in a demo profile (3 present findings, 1 absent).",
        "rf_header": "Red-Flag Checklist",
        "rf_caption": "Adapted from Argo Delphi 2025. Records clinician notes only; never blocks workflow.",
        "rf_count": "Recorded red flags",
        "sec_input": "Add clinical findings",
        "sec_input_help": "Search an English HPO term or synonym. Turkish common findings also work.",
        "ctx_title": "Patient context (optional, not used in ranking)",
        "ctx_age": "Age",
        "ctx_sex": "Sex",
        "ctx_rf": "Red flags",
        "ctx_findings": "Findings",
        "age_label": "Age",
        "age_placeholder": "e.g., 4 years",
        "sex_label": "Sex",
        "sex_Not specified": "Not specified",
        "sex_Female": "Female",
        "sex_Male": "Male",
        "sex_Other": "Other",
        "search_label": "Clinical finding",
        "search_placeholder": "e.g., seizure, hypotonia, nöbet",
        "no_match": "No matching HPO terms found. Try an English term or the common findings list below.",
        "sug_common": "From the common findings list",
        "sug_caption": "Suggested HPO terms",
        "sug_more": "Other HPO suggestions ({n})",
        "syn_prefix": "matched synonym",
        "sem_note": "found by meaning (local semantic search)",
        "btn_add": "Add",
        "btn_added": "Added",
        "or_divider": "or",
        "quick_label": "Pick from common findings (Turkish or English)",
        "quick_placeholder": "Type to filter, e.g. nöbet or seizure",
        "sec_profile": "Patient findings",
        "no_terms": "No terms added yet. Search and add clinical findings above.",
        "cnt_present": "Present",
        "cnt_absent": "Absent",
        "cnt_unknown": "Unknown",
        "btn_clear": "Clear profile",
        "matched_text_lbl": "Matched text",
        "status_present": "Present",
        "status_absent": "Absent",
        "status_unknown": "Unknown",
        "btn_remove": "Remove",
        "profile_tip": "Tip: mark findings you checked and did not find as absent. This helps separate candidates.",
        "sec_results": "Candidate diseases",
        "sec_results_help": "Differential support · up to 5 candidates · IC-weighted, ancestor-propagated HPO matching",
        "abstain_msg": "Insufficient phenotype evidence",
        "abstain_detail": "Ranking starts once the profile has at least 2 present findings.",
        "abstain_hint": "Add {k} more present finding(s) to see candidates.",
        "abstain_progress": "{n} of 2 present findings",
        "card_summary": "{m} of your findings match · {c} conflicting",
        "chip_matched": "{n} matched",
        "chip_conflicting": "{n} conflicting",
        "chip_not_recorded": "{n} not recorded",
        "why_label": "Why this rank:",
        "why_core": (
            "matches {m} of {n} present findings ({e} exact, {b} related). IC-weighted, ancestor-propagated "
            "matching gives specific shared findings more weight than general ones."
        ),
        "why_conf_free": "{c} conflicting finding(s) are listed for review; in the current configuration they do not lower the score.",
        "why_conf_pen": "{c} conflicting finding(s) lowered the score.",
        "why_tie": "Tied with {t} diseases at this match level; order within the tie follows OMIM number only.",
        "pv_matched": "Matched",
        "pv_conflicting": "Conflicting",
        "pv_missing": "Expected, not recorded",
        "pv_more": "+{n} more in full evidence",
        "tag_exact": "exact",
        "tag_related": "related",
        "freq_short": "freq",
        "hdr_matched": "Matched findings",
        "hdr_conflicting": "Conflicting findings",
        "hdr_not_recorded": "Annotated findings not recorded",
        "hdr_not_recorded_help": "Typical findings of this disease that are not in your profile. Checking them can confirm or weaken the candidate.",
        "hdr_genes": "Associated genes (reference information only)",
        "none_txt": "none",
        "match_exact": "exact match",
        "match_broader": "related term",
        "conf_patient_absent": "you marked it absent; the disease usually has it",
        "conf_disease_negated": "the disease is annotated as not having it",
        "ref_freq": "reference freq",
        "test_guidance": "Test guidance",
        "test_note_display": "no verified test recommendation",
        "delta_new": "new",
        "legend_title": "What do the labels mean?",
        "legend_body": (
            "- **exact match:** your finding is the same HPO term as the disease annotation.\n"
            "- **related term:** your finding and the disease term are linked in the HPO hierarchy (broader or narrower).\n"
            "- **[↑2] / [↓1] / [new]:** change of position since your last edit.\n"
            "- **shared level with N diseases:** N diseases have exactly the same match level; their order carries no meaning.\n"
            "- **reference freq:** how often the finding occurs in the disease (0 to 1), from HPO annotations."
        ),
        "footer_label": "Data provenance",
    },
    "TR": {
        "disclaimer_top": "Tanı koymaz · Yalnız araştırma amaçlıdır",
        "disclaimer_sub": "Nadir hastalıklarda ayırıcı tanı düşünmeyi destekler; klinik karar hekime aittir.",
        "not_excluded": "Listede olmayan bir hastalık dışlanmış sayılmaz.",
        "tie_warning": (
            "Gösterilen adaylarla aynı eşleşme düzeyini en çok {n} hastalık paylaşıyor. "
            "Aynı düzeydekilerin sırası yalnız OMIM numarasına göredir ve anlam taşımaz. "
            "Ayırmak için daha özgül bulgular ekleyin."
        ),
        "tie_badge": "{n} hastalıkla aynı düzeyde",
        "brand_tag": "Klinik karar destek · Araştırma prototipi",
        "title": "Nadir Hastalık Ayırıcı Destek",
        "subtitle": "Bulguları solda ekleyin. Sağdaki aday listesi hemen güncellenir.",
        "lang_button": "English",
        "howto_title": "Nasıl kullanılır (3 adım)",
        "howto_body": (
            "1. **Bulgu ekleyin:** İngilizce bulgu (ör. *seizure*) veya Türkçe sık bulgu (ör. *nöbet*) yazın "
            "ya da sık bulgular listesinden seçin.\n"
            "2. **Her bulguyu işaretleyin:** var, yok (bakıldı, bulunmadı) veya bilinmiyor.\n"
            "3. **Adayları okuyun:** bir hastalığın neden listelendiğini görmek için kartını açın. "
            "En az 2 \"var\" bulgu gerekir.\n\n"
            "Kılavuz: `quickstart/ARAYUZ_KULLANIM_KILAVUZU.md` · Sözlük: `quickstart/TERIMLER_SOZLUGU.md`"
        ),
        "sb_patient": "Hasta bilgileri",
        "sb_patient_note": "İsteğe bağlı. Bağlam için kaydedilir; sıralamada kullanılmaz.",
        "sb_title": "Hızlı başlangıç",
        "btn_example": "Örnek vakayı yükle",
        "example_help": "Örnek bir profil doldurur (3 var, 1 yok bulgu).",
        "rf_header": "Kırmızı Bayrak Kontrol Listesi",
        "rf_caption": "Argo Delphi 2025'ten uyarlanmıştır. Yalnız hekim notu kaydeder; hiçbir işlemi engellemez.",
        "rf_count": "İşaretli kırmızı bayrak",
        "sec_input": "Klinik bulgu ekle",
        "sec_input_help": "İngilizce HPO terimi veya eşanlamlısı arayın. Türkçe sık bulgular da aranır.",
        "ctx_title": "Hasta bilgisi (isteğe bağlı, sıralamada kullanılmaz)",
        "ctx_age": "Yaş",
        "ctx_sex": "Cinsiyet",
        "ctx_rf": "Kırmızı bayrak",
        "ctx_findings": "Bulgu",
        "age_label": "Yaş",
        "age_placeholder": "ör. 4 yaş",
        "sex_label": "Cinsiyet",
        "sex_Not specified": "Belirtilmedi",
        "sex_Female": "Kadın",
        "sex_Male": "Erkek",
        "sex_Other": "Diğer",
        "search_label": "Klinik bulgu",
        "search_placeholder": "ör. seizure, hypotonia, nöbet",
        "no_match": "Eşleşen HPO terimi bulunamadı. İngilizce bir terim deneyin veya aşağıdaki sık bulgular listesini kullanın.",
        "sug_common": "Sık bulgular listesinden",
        "sug_caption": "Önerilen HPO terimleri",
        "sug_more": "Diğer HPO önerileri ({n})",
        "syn_prefix": "eşleşen eşanlamlı",
        "sem_note": "anlamca bulundu (yerel anlamsal arama)",
        "btn_add": "Ekle",
        "btn_added": "Eklendi",
        "or_divider": "ya da",
        "quick_label": "Sık bulgulardan seçin (Türkçe veya İngilizce)",
        "quick_placeholder": "Süzmek için yazın, ör. nöbet veya seizure",
        "sec_profile": "Hastanın bulguları",
        "no_terms": "Henüz terim eklenmedi. Yukarıdan klinik bulgu arayıp ekleyin.",
        "cnt_present": "Var",
        "cnt_absent": "Yok",
        "cnt_unknown": "Bilinmiyor",
        "btn_clear": "Profili temizle",
        "matched_text_lbl": "Eşleşen metin",
        "status_present": "Var",
        "status_absent": "Yok",
        "status_unknown": "Bilinmiyor",
        "btn_remove": "Kaldır",
        "profile_tip": "İpucu: Bakıp bulmadığınız bulguları \"yok\" olarak işaretleyin. Bu, adayları ayırmaya yardım eder.",
        "sec_results": "Aday hastalıklar",
        "sec_results_help": "Ayırıcı destek · en çok 5 aday · IC ağırlıklı, ata yayılımlı HPO eşleştirme",
        "abstain_msg": "Yetersiz fenotip kanıtı (sıralama için en az 2 gözlenen bulgu gereklidir)",
        "abstain_detail": "Profilde en az 2 \"var\" bulgu olduğunda sıralama başlar.",
        "abstain_hint": "Adayları görmek için {k} \"var\" bulgu daha ekleyin.",
        "abstain_progress": "2 \"var\" bulgudan {n} tanesi girildi",
        "card_summary": "Bulgularınızdan {m} tanesi eşleşiyor · {c} çelişen",
        "chip_matched": "{n} eşleşen",
        "chip_conflicting": "{n} çelişen",
        "chip_not_recorded": "{n} kaydedilmemiş",
        "why_label": "Sıralama gerekçesi:",
        "why_core": (
            "{n} \"var\" bulgunun {m} tanesiyle eşleşiyor ({e} birebir, {b} ilişkili). IC ağırlıklı, ata yayılımlı "
            "eşleştirmede ortak özgül bulgular genel bulgulardan daha çok ağırlık taşır."
        ),
        "why_conf_free": "{c} çelişen bulgu inceleme için listeleniyor; mevcut ayarda skoru düşürmez.",
        "why_conf_pen": "{c} çelişen bulgu skoru düşürdü.",
        "why_tie": "Bu eşleşme düzeyinde {t} hastalıkla berabere; beraberlik içindeki sıra yalnız OMIM numarasına göredir.",
        "pv_matched": "Eşleşen",
        "pv_conflicting": "Çelişen",
        "pv_missing": "Beklenen, kaydedilmemiş",
        "pv_more": "+{n} tane daha, tüm kanıtlarda",
        "tag_exact": "birebir",
        "tag_related": "ilişkili",
        "freq_short": "sıklık",
        "hdr_matched": "Eşleşen bulgular",
        "hdr_conflicting": "Çelişen bulgular",
        "hdr_not_recorded": "Kaydedilmemiş hastalık bulguları",
        "hdr_not_recorded_help": "Bu hastalıkta sık görülen ama profilinizde olmayan bulgular. Bunlara bakmak adayı güçlendirebilir veya zayıflatabilir.",
        "hdr_genes": "İlişkili genler (yalnız referans bilgisi)",
        "none_txt": "yok",
        "match_exact": "birebir eşleşme",
        "match_broader": "ilişkili terim",
        "conf_patient_absent": "siz \"yok\" işaretlediniz; hastalıkta genellikle bulunur",
        "conf_disease_negated": "hastalıkta bu bulgunun olmadığı kayıtlı",
        "ref_freq": "referans sıklık",
        "test_guidance": "Test rehberliği",
        "test_note_display": "Doğrulanmış test önerisi yoktur (no verified test recommendation)",
        "delta_new": "yeni",
        "legend_title": "Etiketler ne anlama geliyor?",
        "legend_body": (
            "- **birebir eşleşme:** bulgunuz, hastalık anotasyonuyla aynı HPO terimi.\n"
            "- **ilişkili terim:** bulgunuz ile hastalık terimi HPO hiyerarşisinde bağlantılı (daha genel veya daha özel).\n"
            "- **[↑2] / [↓1] / [yeni]:** son değişikliğinizden bu yana sıradaki değişim.\n"
            "- **N hastalıkla aynı düzeyde:** N hastalığın eşleşme düzeyi tam olarak aynı; sıraları anlam taşımaz.\n"
            "- **referans sıklık:** bulgunun hastalıkta ne sıklıkta görüldüğü (0 ile 1 arası), HPO anotasyonlarından."
        ),
        "footer_label": "Veri kaynağı",
    },
}

# Small inline icons (no external assets; the app must stay fully local).
_LOGO_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round">'
    '<path d="M7 3c0 6 10 6 10 12s-10 3-10 6"/><path d="M17 3c0 6-10 6-10 12s10 3 10 6"/>'
    '<path d="M9 7.5h6M9 16.5h6"/></svg>'
)
_SEARCH_IDLE_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="#2F6DB0" stroke-width="1.8" stroke-linecap="round">'
    '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/><path d="M11 8.2v5.6M8.2 11h5.6"/></svg>'
)


def _esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def _inject_css() -> None:
    try:
        css = CSS_PATH.read_text(encoding="utf-8")
    except OSError:
        return  # the app still works unstyled
    st.html(f"<style>{css}</style>")


@st.cache_resource
def load_resources() -> tuple[Ontology, Annotations, Genes, dict[str, Any], dict[str, Any]]:
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    genes = load_genes(DATA_DIR / "genes_to_disease.txt", DATA_DIR / "VERSIONS.json")
    cfg = load_config(CFG_PATH)
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))
    return onto, ann, genes, cfg, versions


@st.cache_resource
def load_semantic(_onto: Ontology) -> SemanticIndex | None:
    """Optional local semantic search (R1); None -> lexical search only."""
    return load_semantic_index(_onto)


def _init_session_state() -> None:
    if "ui_lang" not in st.session_state:
        st.session_state.ui_lang = "EN"
    if "profile_terms" not in st.session_state:
        st.session_state.profile_terms = {}
    if "patient_age" not in st.session_state:
        st.session_state.patient_age = ""
    if "patient_sex" not in st.session_state:
        st.session_state.patient_sex = "Not specified"
    if "prev_ranks" not in st.session_state:
        st.session_state.prev_ranks = {}
    if "prev_profile_sig" not in st.session_state:
        st.session_state.prev_profile_sig = None
    if "last_deltas" not in st.session_state:
        st.session_state.last_deltas = {}


def _t(key: str) -> str:
    lang = st.session_state.get("ui_lang", "EN")
    return UI_TEXT.get(lang, UI_TEXT["EN"])[key]


def _add_term(term_id: str, matched_text: str, kind: str, onto: Ontology, status: str = "present") -> None:
    cid = onto.canon(term_id)
    if cid not in st.session_state.profile_terms:
        st.session_state.profile_terms[cid] = {
            "status": status,
            "matched_text": matched_text,
            "kind": kind,
        }


def _remove_term(term_id: str) -> None:
    st.session_state.profile_terms.pop(term_id, None)
    st.session_state.pop(f"status_{term_id}", None)


# --- widget callbacks (run before the next render, so they may reset widget state) ---


def _cb_add(term_id: str, matched_text: str, kind: str) -> None:
    onto = load_resources()[0]
    _add_term(term_id, matched_text, kind, onto)
    st.session_state.finding_query = ""


def _cb_quick_pick() -> None:
    tid = st.session_state.get("quick_pick")
    if tid:
        row = BY_ID[tid]
        label = row[3] if st.session_state.ui_lang == "TR" else row[2]
        _add_term(tid, label, "common", load_resources()[0])
    st.session_state.quick_pick = None


def _cb_clear() -> None:
    for tid in list(st.session_state.profile_terms.keys()):
        _remove_term(tid)
    reset_assistant_state()


def _cb_load_example() -> None:
    _cb_clear()
    onto = load_resources()[0]
    for tid, status in EXAMPLE_PROFILE:
        name = onto.terms.get(tid, {}).get("name", tid)
        _add_term(tid, name, "example", onto, status=status)
    st.session_state.finding_query = ""


def _build_profile(onto: Ontology) -> Profile:
    observed: list[str] = []
    excluded: list[str] = []
    unknown: list[str] = []
    for tid, meta in st.session_state.profile_terms.items():
        status = meta["status"]
        if status == "present":
            observed.append(tid)
        elif status == "absent":
            excluded.append(tid)
        else:
            unknown.append(tid)
    age = st.session_state.patient_age.strip() or None
    sex = (
        None
        if st.session_state.patient_sex == "Not specified"
        else st.session_state.patient_sex
    )
    return Profile(
        observed=observed,
        excluded=excluded,
        unknown=unknown,
        age=age,
        sex=sex,
        onto=onto,
    )


def _cb_toggle_lang() -> None:
    st.session_state.ui_lang = "TR" if st.session_state.ui_lang == "EN" else "EN"
    # A select box keeps its shown label in the browser across reruns; writing the value back
    # makes Streamlit send it again with the new language's label.
    st.session_state.patient_sex = st.session_state.get("patient_sex", "Not specified")


def _red_flag_count() -> int:
    return sum(1 for key, _en, _tr in RED_FLAG_ITEMS if st.session_state.get(key))


def _render_sidebar() -> None:
    lang = st.session_state.ui_lang
    with st.sidebar:
        # 1) Patient information (context only; never passed to the ranker as a feature)
        st.markdown(f'<div class="ar-sb-h">{_esc(_t("sb_patient"))}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ar-sb-note">{_esc(_t("sb_patient_note"))}</div>', unsafe_allow_html=True)
        st.text_input(
            _t("age_label"),
            key="patient_age",
            placeholder=_t("age_placeholder"),
        )
        st.selectbox(
            _t("sex_label"),
            options=SEX_OPTIONS,
            format_func=lambda opt, _l=lang: UI_TEXT[_l][f"sex_{opt}"],
            key="patient_sex",
        )

        # 2) Quick start
        st.markdown('<div class="ar-sb-sep"></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ar-sb-h">{_esc(_t("sb_title"))}</div>', unsafe_allow_html=True)
        st.button(
            _t("btn_example"),
            key="load_example",
            on_click=_cb_load_example,
            help=_t("example_help"),
            type="primary",
            icon=":material/assignment:",
            use_container_width=True,
        )
        with st.expander(_t("howto_title"), expanded=not st.session_state.profile_terms):
            st.markdown(_t("howto_body"))

        # 3) Red-flag checklist
        st.markdown('<div class="ar-sb-sep"></div>', unsafe_allow_html=True)
        n_flags = _red_flag_count()
        badge_cls = "ar-sb-badge on" if n_flags else "ar-sb-badge"
        st.markdown(
            f'<div class="ar-sb-h rf">{_esc(_t("rf_header"))}'
            f'<span class="{badge_cls}">{n_flags} / {len(RED_FLAG_ITEMS)}</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="ar-sb-note">{_esc(_t("rf_caption"))}</div>', unsafe_allow_html=True)
        checked = 0
        for key, label_en, label_tr in RED_FLAG_ITEMS:
            label = label_tr if lang == "TR" else label_en
            if st.checkbox(label, key=key):
                checked += 1
        st.caption(f"{_t('rf_count')}: {checked} / {len(RED_FLAG_ITEMS)}")


def _toggle_ai_panel() -> None:
    st.session_state.ai_panel_open = not st.session_state.get("ai_panel_open", True)


def _render_header(ai_enabled: bool = False) -> None:
    if ai_enabled:
        col_brand, col_ai, col_lang = st.columns([4, 1, 1], vertical_alignment="center")
        with col_ai:
            is_open = st.session_state.get("ai_panel_open", True)
            lang = st.session_state.ui_lang
            st.button(
                AI_TEXT[lang]["toggle_close" if is_open else "toggle_open"],
                key="toggle_ai",
                on_click=_toggle_ai_panel,
                icon=":material/auto_awesome:",
                use_container_width=True,
            )
    else:
        col_brand, col_lang = st.columns([5, 1], vertical_alignment="center")
    with col_brand:
        st.markdown(
            '<div class="ar-header">'
            f'<div class="ar-logo">{_LOGO_SVG}</div>'
            "<div>"
            f'<div class="ar-eyebrow">ARDDS · {_esc(_t("brand_tag"))}</div>'
            f'<div class="ar-title">{_esc(_t("title"))}</div>'
            f'<div class="ar-subtitle">{_esc(_t("subtitle"))}</div>'
            "</div></div>",
            unsafe_allow_html=True,
        )
    with col_lang:
        st.button(
            _t("lang_button"),
            key="toggle_lang",
            on_click=_cb_toggle_lang,
            icon=":material/translate:",
            use_container_width=True,
        )

    # Regulatory notice sits right under the title so it is the first thing read on every screen.
    with st.container(key="notice_research"):
        st.warning(f"**{_t('disclaimer_top')}** · {_t('disclaimer_sub')}", icon=":material/science:")


def _render_context_strip() -> None:
    terms = st.session_state.profile_terms
    lang = st.session_state.ui_lang
    items = [f'<span class="ar-ctx">{_esc(_t("ctx_findings"))} <b>{len(terms)}</b></span>']
    age = str(st.session_state.get("patient_age", "")).strip()
    if age:
        items.append(f'<span class="ar-ctx">{_esc(_t("ctx_age"))} <b>{_esc(age)}</b></span>')
    sex = st.session_state.get("patient_sex", "Not specified")
    if sex != "Not specified":
        items.append(
            f'<span class="ar-ctx">{_esc(_t("ctx_sex"))} <b>{_esc(UI_TEXT[lang][f"sex_{sex}"])}</b></span>'
        )
    n_flags = _red_flag_count()
    if n_flags:
        items.append(
            f'<span class="ar-ctx rf">{_esc(_t("ctx_rf"))} <b>{n_flags} / {len(RED_FLAG_ITEMS)}</b></span>'
        )
    if len(items) == 1:
        return  # nothing beyond the finding count, which the findings card already shows
    st.markdown(f'<div class="ar-context">{"".join(items)}</div>', unsafe_allow_html=True)


def _render_footer(versions: dict[str, Any]) -> None:
    parts = [f"ARDDS v{__version__}"]
    for fname in ("hp.obo", "phenotype.hpoa", "genes_to_disease.txt"):
        entry = versions.get("files", {}).get(fname, {})
        rel = entry.get("release") or versions.get("release") or "unknown"
        short_sha = str(entry.get("sha256") or "")[:8]
        parts.append(f"{fname} ({rel}, sha256:{short_sha})")
    st.markdown(
        f'<div class="ar-footer"><b>{_esc(_t("footer_label"))}</b> · {_esc(" | ".join(parts))}</div>',
        unsafe_allow_html=True,
    )


def _section_header(step: str, title: str, count: int | None = None, help_text: str = "") -> None:
    count_html = f'<span class="ar-sec-count">{count}</span>' if count is not None else ""
    help_html = f'<div class="ar-sec-help">{_esc(help_text)}</div>' if help_text else ""
    st.markdown(
        f'<div class="ar-sec"><span class="ar-step">{_esc(step)}</span>'
        f'<span class="ar-sec-title">{_esc(title)}</span>{count_html}</div>{help_html}',
        unsafe_allow_html=True,
    )


def _suggestion_row(label_md: str, tid: str, matched_text: str, kind: str, key: str, onto: Ontology) -> None:
    col_txt, col_btn = st.columns([4, 1.45], vertical_alignment="center")
    with col_txt:
        st.markdown(label_md, unsafe_allow_html=True)
    with col_btn:
        already = onto.canon(tid) in st.session_state.profile_terms
        st.button(
            _t("btn_added") if already else _t("btn_add"),
            key=key,
            disabled=already,
            on_click=_cb_add,
            args=(tid, matched_text, kind),
            icon=":material/check:" if already else ":material/add:",
            use_container_width=True,
        )


def _render_search_card(onto: Ontology) -> None:
    lang = st.session_state.ui_lang
    with st.container(key="card_input"):
        _section_header("1", _t("sec_input"), help_text=_t("sec_input_help"))

        query = st.text_input(
            _t("search_label"),
            key="finding_query",
            placeholder=_t("search_placeholder"),
            icon=":material/search:",
        )

        if query.strip():
            suggestions = hybrid_search(onto, query, load_semantic(onto), k=10)
            # Common-list hits are shown only when the English HPO search did not already return them
            # (typically for Turkish queries such as "nöbet").
            hpo_ids = {onto.canon(s["id"]) for s in suggestions}
            common_hits = [row for row in match_common(query) if row[1] not in hpo_ids]
            if not common_hits and not suggestions:
                st.info(_t("no_match"), icon=":material/search_off:")
            if common_hits:
                st.markdown(f'<div class="ar-sug-cap">{_esc(_t("sug_common"))}</div>', unsafe_allow_html=True)
                with st.container(key="sug_list_common"):
                    for _cat, tid, en, tr in common_hits:
                        first, second = (tr, en) if lang == "TR" else (en, tr)
                        label = f'**{_esc(first)}** `{tid}`  \n<span class="ar-syn">{_esc(second)}</span>'
                        _suggestion_row(label, tid, tr if lang == "TR" else en, "common", f"addc_{tid}", onto)
            if suggestions:
                # When the common list already matched (usually a Turkish query), the English HPO hits are
                # mostly loose spelling matches, so they are folded away instead of crowding the screen.
                box = (
                    st.expander(_t("sug_more").format(n=len(suggestions)), expanded=False)
                    if common_hits
                    else st.container()
                )
                with box:
                    if not common_hits:
                        st.markdown(f'<div class="ar-sug-cap">{_esc(_t("sug_caption"))}</div>', unsafe_allow_html=True)
                    with st.container(key="sug_list"):
                        for sug in suggestions:
                            tid = sug["id"]
                            match_note = (
                                f'  \n<span class="ar-syn">{_esc(_t("syn_prefix"))}: '
                                f'"{_esc(sug["matched_text"])}"</span>'
                                if sug["kind"] == "synonym"
                                else f'  \n<span class="ar-syn">{_esc(_t("sem_note"))}</span>'
                                if sug["kind"] == "semantic"
                                else ""
                            )
                            _suggestion_row(
                                f"**{_esc(sug['name'])}** `{tid}`{match_note}",
                                tid,
                                sug["matched_text"],
                                sug["kind"],
                                f"add_{tid}",
                                onto,
                            )

        st.markdown(f'<div class="ar-or">{_esc(_t("or_divider"))}</div>', unsafe_allow_html=True)
        st.selectbox(
            _t("quick_label"),
            options=[row[1] for row in COMMON_FINDINGS],
            index=None,
            format_func=lambda tid, _l=lang: (
                f"{BY_ID[tid][3]} · {BY_ID[tid][2]}" if _l == "TR" else f"{BY_ID[tid][2]} · {BY_ID[tid][3]}"
            ),
            placeholder=_t("quick_placeholder"),
            key="quick_pick",
            on_change=_cb_quick_pick,
        )


def _render_profile_card(onto: Ontology) -> None:
    lang = st.session_state.ui_lang
    terms = st.session_state.profile_terms
    with st.container(key="card_profile"):
        with st.container(key="profile_head"):
            col_h, col_clr = st.columns([2.4, 1.6], vertical_alignment="center")
        with col_h:
            _section_header("2", _t("sec_profile"), count=len(terms))
        if not terms:
            st.markdown(f'<div class="ar-empty">{_esc(_t("no_terms"))}</div>', unsafe_allow_html=True)
            return
        with col_clr:
            st.button(
                _t("btn_clear"),
                key="clear_profile",
                on_click=_cb_clear,
                icon=":material/delete_sweep:",
                use_container_width=True,
            )

        n_pres = sum(1 for m in terms.values() if m["status"] == "present")
        n_abs = sum(1 for m in terms.values() if m["status"] == "absent")
        n_unk = sum(1 for m in terms.values() if m["status"] == "unknown")
        st.markdown(
            '<div class="ar-stats">'
            f'<span class="ar-stat present"><span class="dot"></span>{_esc(_t("cnt_present"))} {n_pres}</span>'
            f'<span class="ar-stat absent"><span class="dot"></span>{_esc(_t("cnt_absent"))} {n_abs}</span>'
            f'<span class="ar-stat unknown"><span class="dot"></span>{_esc(_t("cnt_unknown"))} {n_unk}</span>'
            "</div>",
            unsafe_allow_html=True,
        )

        for tid in list(terms.keys()):
            meta = terms[tid]
            term_name = onto.terms.get(tid, {}).get("name", tid)
            tr_label = BY_ID[tid][3] if (lang == "TR" and tid in BY_ID) else ""
            # The radio's latest value is already in session_state, so the accent colour follows it at once.
            shown_status = st.session_state.get(f"status_{tid}", meta["status"])
            row_key = f"term_{shown_status}_{tid.replace(':', '_')}"
            with st.container(key=row_key):
                col_name, col_rm = st.columns([8, 1], vertical_alignment="top")
                with col_name:
                    line = f'<span class="ar-term-name">{_esc(term_name)}</span> `{tid}`'
                    if tr_label:
                        line += f'  \n<span class="ar-term-sub">{_esc(tr_label)}</span>'
                    elif fold(meta["matched_text"]) != fold(term_name):
                        line += (
                            f'  \n<span class="ar-term-sub">{_esc(_t("matched_text_lbl"))}: '
                            f'<i>{_esc(meta["matched_text"])}</i></span>'
                        )
                    st.markdown(line, unsafe_allow_html=True)
                with col_rm:
                    st.button(
                        "",
                        key=f"remove_{tid}",
                        on_click=_remove_term,
                        args=(tid,),
                        help=_t("btn_remove"),
                        icon=":material/close:",
                        use_container_width=True,
                    )
                cur_status = meta["status"]
                new_status = st.radio(
                    f"Status for {tid}",
                    options=STATUS_OPTIONS,
                    index=STATUS_OPTIONS.index(cur_status),
                    format_func=lambda opt, _l=lang: UI_TEXT[_l][f"status_{opt}"],
                    key=f"status_{tid}",
                    horizontal=True,
                    label_visibility="collapsed",
                )
                if new_status != cur_status:
                    terms[tid]["status"] = new_status
        st.markdown(f'<div class="ar-tip">{_esc(_t("profile_tip"))}</div>', unsafe_allow_html=True)


def _render_input_section(onto: Ontology) -> Profile:
    _render_search_card(onto)
    _render_profile_card(onto)
    return _build_profile(onto)


def _term_label(onto: Ontology, term_id: str) -> str:
    name = onto.terms.get(term_id, {}).get("name", term_id)
    return f"{name} (`{term_id}`)"


def _profile_signature(profile: Profile) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    return (
        tuple(sorted(profile.observed)),
        tuple(sorted(profile.excluded)),
        tuple(sorted(profile.unknown)),
    )


def _compute_rank_deltas(
    prev_ranks: dict[str, int],
    candidates: list[dict[str, Any]],
) -> dict[str, str]:
    if not prev_ranks:
        return {}
    deltas: dict[str, str] = {}
    for cand in candidates:
        dis_id = cand["disease_id"]
        cur = cand["rank"]
        if dis_id not in prev_ranks:
            deltas[dis_id] = "new"
        else:
            prev = prev_ranks[dis_id]
            if cur < prev:
                deltas[dis_id] = f"↑{prev - cur}"
            elif cur > prev:
                deltas[dis_id] = f"↓{cur - prev}"
    return deltas


def _name(onto: Ontology, term_id: str) -> str:
    return onto.terms.get(term_id, {}).get("name", term_id)


def _rationale_html(
    cand: dict[str, Any],
    exp: dict[str, list[dict[str, Any]]],
    profile: Profile,
    onto: Ontology,
    cfg: dict[str, Any],
) -> str:
    """Plain-language reason for the position, built only from rank()/explain() output."""
    n_obs = len({onto.canon(t) for t in profile.observed})
    n_exact = sum(1 for m in exp["matched"] if m["match"] == "exact")
    n_rel = len(exp["matched"]) - n_exact
    text = _t("why_core").format(m=len(exp["matched"]), n=n_obs, e=n_exact, b=n_rel)
    n_conf = len(exp["conflicting"])
    if n_conf:
        # Conflicts only move the score when the frozen config sets a penalty (absent_penalty is 0.0 today).
        penalised = float(cfg.get("absent_penalty", 0.0)) > 0.0
        text += " " + _t("why_conf_pen" if penalised else "why_conf_free").format(c=n_conf)
    tied = cand.get("tied_with", 1)
    if tied > 1:
        text += " " + _t("why_tie").format(t=tied)
    return f'<div class="ar-why"><b>{_esc(_t("why_label"))}</b> {_esc(text)}</div>'


def _preview_html(exp: dict[str, list[dict[str, Any]]], onto: Ontology) -> str:
    matched = exp["matched"]
    conflicting = exp["conflicting"]
    missing = exp["not_recorded"]

    left = [f'<div class="ar-pv-h">{_esc(_t("pv_matched"))}</div>']
    if not matched:
        left.append(f'<div class="ar-pv-none">{_esc(_t("none_txt"))}</div>')
    for m in matched[:PREVIEW_MATCHED]:
        tag = _t("tag_exact") if m["match"] == "exact" else _t("tag_related")
        left.append(
            f'<div class="ar-pv-item ok"><span class="mk">✓</span>'
            f'<span>{_esc(_name(onto, m["patient"]))}</span><span class="tg">{_esc(tag)}</span></div>'
        )
    if len(matched) > PREVIEW_MATCHED:
        left.append(f'<div class="ar-pv-more">{_esc(_t("pv_more").format(n=len(matched) - PREVIEW_MATCHED))}</div>')
    if conflicting:
        left.append(f'<div class="ar-pv-h" style="margin-top:8px">{_esc(_t("pv_conflicting"))}</div>')
        for c in conflicting[:PREVIEW_MATCHED]:
            left.append(
                f'<div class="ar-pv-item cf"><span class="mk">!</span><span>{_esc(_name(onto, c["term"]))}</span></div>'
            )

    right = [f'<div class="ar-pv-h">{_esc(_t("pv_missing"))}</div>']
    if not missing:
        right.append(f'<div class="ar-pv-none">{_esc(_t("none_txt"))}</div>')
    for nr in missing[:PREVIEW_MISSING]:
        right.append(
            f'<div class="ar-pv-item ms"><span class="mk">○</span><span>{_esc(_name(onto, nr["term"]))}</span>'
            f'<span class="fq">{_esc(_t("freq_short"))} {nr["freq"]:.2f}</span></div>'
        )
    if len(missing) > PREVIEW_MISSING:
        right.append(f'<div class="ar-pv-more">{_esc(_t("pv_more").format(n=len(missing) - PREVIEW_MISSING))}</div>')

    return f'<div class="ar-pv"><div class="ar-pv-col">{"".join(left)}</div><div class="ar-pv-col">{"".join(right)}</div></div>'


def _render_full_evidence(exp: dict[str, list[dict[str, Any]]], ginfo: dict[str, Any], onto: Ontology) -> None:
    st.markdown(f'<div class="ar-ev-h">{_esc(_t("hdr_matched"))}</div>', unsafe_allow_html=True)
    if not exp["matched"]:
        st.markdown(f'<div class="ar-pv-none">{_esc(_t("none_txt"))}</div>', unsafe_allow_html=True)
    else:
        lines = []
        for m in exp["matched"]:
            p_lbl = _term_label(onto, m["patient"])
            if m["match"] == "exact":
                lines.append(f"- {p_lbl} — {_t('match_exact')}")
            else:
                d_lbl = _term_label(onto, m["disease"])
                lines.append(f"- {p_lbl} → {d_lbl} — {_t('match_broader')}")
        st.markdown("\n".join(lines))

    st.markdown(f'<div class="ar-ev-h">{_esc(_t("hdr_conflicting"))}</div>', unsafe_allow_html=True)
    if not exp["conflicting"]:
        st.markdown(f'<div class="ar-pv-none">{_esc(_t("none_txt"))}</div>', unsafe_allow_html=True)
    else:
        lines = []
        for c in exp["conflicting"]:
            reason = UI_TEXT[st.session_state.ui_lang].get(f"conf_{c['reason']}", c["reason"])
            lines.append(f"- {_term_label(onto, c['term'])} — {reason}")
        st.markdown("\n".join(lines))

    st.markdown(
        f'<div class="ar-ev-h">{_esc(_t("hdr_not_recorded"))}</div>'
        f'<div class="ar-ev-help">{_esc(_t("hdr_not_recorded_help"))}</div>',
        unsafe_allow_html=True,
    )
    if not exp["not_recorded"]:
        st.markdown(f'<div class="ar-pv-none">{_esc(_t("none_txt"))}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            "\n".join(
                f"- {_term_label(onto, nr['term'])} ({_t('ref_freq')}: {nr['freq']:.2f})"
                for nr in exp["not_recorded"]
            )
        )

    st.markdown(f'<div class="ar-ev-h">{_esc(_t("hdr_genes"))}</div>', unsafe_allow_html=True)
    if not ginfo["genes"]:
        st.markdown(f'<div class="ar-pv-none">{_esc(_t("none_txt"))}</div>', unsafe_allow_html=True)
    else:
        chips = "".join(f'<span class="ar-gene">{_esc(g["symbol"])}</span>' for g in ginfo["genes"])
        sources = sorted({f"{g['source']}, {g['version']}" for g in ginfo["genes"]})
        st.markdown(
            f'<div class="ar-genes">{chips}</div><div class="ar-ref">{_esc(" · ".join(sources))}</div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        f'<div class="ar-testnote"><b>{_esc(_t("test_guidance"))}:</b> {_esc(_t("test_note_display"))}</div>',
        unsafe_allow_html=True,
    )


def _render_candidate(
    cand: dict[str, Any],
    delta_tag: str,
    profile: Profile,
    ann: Annotations,
    onto: Ontology,
    genes: Genes,
    cfg: dict[str, Any],
) -> None:
    dis_id = cand["disease_id"]
    exp = explain(profile, dis_id, ann, onto)
    ginfo = genes.for_disease(dis_id)

    # Rank change and tie size stay in the title text ("[↑2]", "[new]", "shared level with N"),
    # rendered as small badges.
    if delta_tag == "new":
        badge = f" :blue-badge[{_t('delta_new')}]"
    elif delta_tag.startswith("↑"):
        badge = f" :green-badge[{delta_tag}]"
    elif delta_tag:
        badge = f" :orange-badge[{delta_tag}]"
    else:
        badge = ""
    tied = cand.get("tied_with", 1)
    tie_tag = f" :gray-badge[{_t('tie_badge').format(n=tied)}]" if tied > 1 else ""
    header = f"#{cand['rank']} — {cand['name']} ({dis_id}){badge}{tie_tag}"

    with st.container(key=f"cand_{cand['rank']}"):
        with st.expander(header, expanded=False):
            _render_full_evidence(exp, ginfo, onto)

        n_conf = len(exp["conflicting"])
        conf_cls = "ar-chip c" if n_conf else "ar-chip c zero"
        st.markdown(
            '<div class="ar-chips">'
            f'<span class="ar-chip m">{_esc(_t("chip_matched").format(n=len(exp["matched"])))}</span>'
            f'<span class="{conf_cls}">{_esc(_t("chip_conflicting").format(n=n_conf))}</span>'
            f'<span class="ar-chip">{_esc(_t("chip_not_recorded").format(n=len(exp["not_recorded"])))}</span>'
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(_rationale_html(cand, exp, profile, onto, cfg), unsafe_allow_html=True)
        st.markdown(_preview_html(exp, onto), unsafe_allow_html=True)


def _render_abstain(profile: Profile) -> None:
    n_obs = min(len(profile.observed), 2)
    segs = "".join(f'<span class="seg{" on" if i < n_obs else ""}"></span>' for i in range(2))
    st.markdown(
        '<div class="ar-abstain">'
        f'<div class="ic">{_SEARCH_IDLE_SVG}</div>'
        f'<div class="t">{_esc(_t("abstain_msg"))}</div>'
        f'<div class="d">{_esc(_t("abstain_detail"))} '
        f'{_esc(_t("abstain_hint").format(k=max(1, 2 - len(profile.observed))))}</div>'
        f'<div class="ar-progress">{segs}<span class="lbl">{_esc(_t("abstain_progress").format(n=n_obs))}</span></div>'
        "</div>",
        unsafe_allow_html=True,
    )


def _not_excluded_note() -> None:
    st.markdown(
        f'<div class="ar-note"><span class="i">i</span><span>{_esc(_t("not_excluded"))}</span></div>',
        unsafe_allow_html=True,
    )


def _render_results_section(
    profile: Profile,
    ann: Annotations,
    onto: Ontology,
    genes: Genes,
    cfg: dict[str, Any],
) -> dict[str, Any]:
    with st.container(key="card_results"):
        _section_header("3", _t("sec_results"), help_text=_t("sec_results_help"))
        result = rank(profile, ann, onto, cfg, k=5)
        sig = _profile_signature(profile)

        if result["abstain"]:
            st.session_state.prev_ranks = {}
            st.session_state.last_deltas = {}
            st.session_state.prev_profile_sig = sig
            _render_abstain(profile)
            _not_excluded_note()
            return result

        if sig != st.session_state.prev_profile_sig:
            deltas = _compute_rank_deltas(st.session_state.prev_ranks, result["candidates"])
            st.session_state.last_deltas = deltas
            st.session_state.prev_ranks = {
                c["disease_id"]: c["rank"] for c in result["candidates"]
            }
            st.session_state.prev_profile_sig = sig
        else:
            deltas = st.session_state.last_deltas

        _not_excluded_note()
        max_tied = max((c.get("tied_with", 1) for c in result["candidates"]), default=1)
        if max_tied > 1:
            with st.container(key="notice_tie"):
                st.warning(_t("tie_warning").format(n=max_tied), icon=":material/balance:")
        for cand in result["candidates"]:
            _render_candidate(cand, deltas.get(cand["disease_id"], ""), profile, ann, onto, genes, cfg)

        with st.popover(_t("legend_title"), icon=":material/help:", use_container_width=True):
            st.markdown(_t("legend_body"))
    return result


@st.cache_resource
def load_knowledge(phenopacket_summary: str) -> KnowledgeBase:
    """Read-only knowledge indices; patient-independent, so shared safely across sessions."""
    onto, ann, _genes, cfg, versions = load_resources()
    pps = Path(phenopacket_summary) if phenopacket_summary else None
    return KnowledgeBase(onto, ann, DATA_DIR / "phenotype.hpoa", versions, cfg, pps)


def _render_assistant(ai_cfg, profile, result, onto, ann, genes, cfg, versions) -> None:
    lang = st.session_state.ui_lang
    checked = [(key, en) for key, en, _tr in RED_FLAG_ITEMS if st.session_state.get(key)]
    labels = {key: (tr if lang == "TR" else en) for key, en, tr in RED_FLAG_ITEMS}
    # The snapshot is built from the exact rank() result the results card just rendered.
    ctx = build_case_context(profile, result, ann, onto, genes, cfg, checked)
    pps = ai_cfg.phenopacket_summary or DEFAULT_PHENOPACKET_SUMMARY
    service = AssistantService(build_provider(ai_cfg), load_knowledge(str(pps)), ai_cfg.max_tokens)
    render_assistant_panel(ctx, service, ai_cfg, lang, labels)


def main() -> None:
    st.set_page_config(
        page_title="ARDDS · Rare Disease Differential Support",
        page_icon="🧬",
        layout="wide",
        initial_sidebar_state="auto",
    )
    _init_session_state()
    _inject_css()
    onto, ann, genes, cfg, versions = load_resources()

    ai_cfg = load_ai_config(dotenv_path=DOTENV_PATH)

    _render_sidebar()
    _render_header(ai_enabled=ai_cfg.enabled)
    _render_context_strip()

    if not ai_cfg.enabled or not st.session_state.get("ai_panel_open", True):
        # Default path (AI off): exactly the original two-column layout, no assistant code runs.
        col_in, col_out = st.columns([21, 20], gap="large")
        with col_in:
            profile = _render_input_section(onto)
        with col_out:
            _render_results_section(profile, ann, onto, genes, cfg)
    else:
        col_in, col_out, col_ai = st.columns([17, 18, 17], gap="medium")
        with col_in:
            profile = _render_input_section(onto)
        with col_out:
            result = _render_results_section(profile, ann, onto, genes, cfg)
        with col_ai:
            _render_assistant(ai_cfg, profile, result, onto, ann, genes, cfg, versions)
    _render_footer(versions)


if __name__ == "__main__":
    main()
