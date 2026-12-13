"""ARDDS local Streamlit prototype (U7 input screen + U8 results panel)."""

from __future__ import annotations

import json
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
from ardds.search import search_terms

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"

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

UI_TEXT: dict[str, dict[str, str]] = {
    "EN": {
        "disclaimer_top": DISCLAIMER_TOP,
        "not_excluded": NOT_EXCLUDED_NOTE,
        "tie_warning": (
            "Up to {n} diseases share the same match level as the candidates shown. "
            "Within a shared level, order is by OMIM number only and carries no meaning. "
            "Add more specific findings to separate them."
        ),
        "tie_badge": "shared level with {n} diseases",
        "title": "ARDDS · Rare Disease Differential Support",
        "subtitle": "Add findings on the left. The candidate list on the right updates at once.",
        "lang_button": "🇹🇷 Türkçe'ye geç",
        "howto_title": "How to use (3 steps)",
        "howto_body": (
            "1. **Add findings:** type an English finding (e.g. *seizure*) or a Turkish common finding "
            "(e.g. *nöbet*), or pick one from the common findings list.\n"
            "2. **Mark each finding:** ✅ present, ❌ absent (checked and not found), ❓ unknown.\n"
            "3. **Read the candidates:** open a card to see why a disease is listed. "
            "At least 2 present findings are needed.\n\n"
            "Guide: `quickstart/ARAYUZ_KULLANIM_KILAVUZU.md` · Glossary: `quickstart/TERIMLER_SOZLUGU.md`"
        ),
        "sb_title": "Quick start",
        "btn_example": "Load example case",
        "example_help": "Fills in a demo profile (3 present findings, 1 absent).",
        "rf_header": "Red-Flag Checklist",
        "rf_caption": "Adapted from Argo Delphi 2025. Records clinician notes only; never blocks workflow.",
        "rf_count": "Recorded red flags",
        "sec_input": "1. Add clinical findings",
        "ctx_title": "Patient context (optional, not used in ranking)",
        "age_label": "Age (optional, not used in ranking)",
        "age_placeholder": "e.g., 4 years",
        "sex_label": "Sex (optional, not used in ranking)",
        "sex_Not specified": "Not specified",
        "sex_Female": "Female",
        "sex_Male": "Male",
        "sex_Other": "Other",
        "search_label": "Search clinical finding (English HPO term or synonym; Turkish common findings also work)",
        "search_placeholder": "e.g., seizure, hypotonia, nöbet",
        "no_match": "No matching HPO terms found. Try an English term or the common findings list below.",
        "sug_common": "From the common findings list:",
        "sug_caption": "Suggested HPO terms (select to add to profile):",
        "sug_more": "Other HPO suggestions ({n})",
        "syn_prefix": "matched synonym",
        "btn_add": "Add",
        "btn_added": "Added",
        "quick_label": "Or pick from common findings (Turkish or English)",
        "quick_placeholder": "Type to filter, e.g. nöbet or seizure",
        "sec_profile": "2. Patient findings",
        "no_terms": "No terms added yet. Search and add clinical findings above.",
        "cnt_present": "Present",
        "cnt_absent": "Absent",
        "cnt_unknown": "Unknown",
        "btn_clear": "Clear profile",
        "matched_text_lbl": "Matched text",
        "status_present": "✅ present",
        "status_absent": "❌ absent",
        "status_unknown": "❓ unknown",
        "btn_remove": "Remove",
        "profile_tip": "Tip: mark findings you checked and did not find as absent. This helps separate candidates.",
        "sec_results": "3. Candidate diseases (differential support)",
        "abstain_msg": "Insufficient phenotype evidence",
        "abstain_hint": "Add {k} more present finding(s) to see candidates.",
        "card_summary": "{m} of your findings match · {c} conflicting",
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
    },
    "TR": {
        "disclaimer_top": "Tanı koymaz · Yalnız araştırma amaçlıdır",
        "not_excluded": "Listede olmayan bir hastalık dışlanmış sayılmaz.",
        "tie_warning": (
            "Gösterilen adaylarla aynı eşleşme düzeyini en çok {n} hastalık paylaşıyor. "
            "Aynı düzeydekilerin sırası yalnız OMIM numarasına göredir ve anlam taşımaz. "
            "Ayırmak için daha özgül bulgular ekleyin."
        ),
        "tie_badge": "{n} hastalıkla aynı düzeyde",
        "title": "ARDDS · Nadir Hastalık Ayırıcı Destek",
        "subtitle": "Bulguları solda ekleyin. Sağdaki aday listesi hemen güncellenir.",
        "lang_button": "🇬🇧 Switch to English",
        "howto_title": "Nasıl kullanılır (3 adım)",
        "howto_body": (
            "1. **Bulgu ekleyin:** İngilizce bulgu (ör. *seizure*) veya Türkçe sık bulgu (ör. *nöbet*) yazın "
            "ya da sık bulgular listesinden seçin.\n"
            "2. **Her bulguyu işaretleyin:** ✅ var, ❌ yok (bakıldı, bulunmadı), ❓ bilinmiyor.\n"
            "3. **Adayları okuyun:** bir hastalığın neden listelendiğini görmek için kartını açın. "
            "En az 2 \"var\" bulgu gerekir.\n\n"
            "Kılavuz: `quickstart/ARAYUZ_KULLANIM_KILAVUZU.md` · Sözlük: `quickstart/TERIMLER_SOZLUGU.md`"
        ),
        "sb_title": "Hızlı başlangıç",
        "btn_example": "Örnek vakayı yükle",
        "example_help": "Örnek bir profil doldurur (3 var, 1 yok bulgu).",
        "rf_header": "Kırmızı Bayrak Kontrol Listesi",
        "rf_caption": "Argo Delphi 2025'ten uyarlanmıştır. Yalnız hekim notu kaydeder; hiçbir işlemi engellemez.",
        "rf_count": "İşaretli kırmızı bayrak",
        "sec_input": "1. Klinik bulgu ekle",
        "ctx_title": "Hasta bilgisi (isteğe bağlı, sıralamada kullanılmaz)",
        "age_label": "Yaş (isteğe bağlı, sıralamada kullanılmaz)",
        "age_placeholder": "ör. 4 yaş",
        "sex_label": "Cinsiyet (isteğe bağlı, sıralamada kullanılmaz)",
        "sex_Not specified": "Belirtilmedi",
        "sex_Female": "Kadın",
        "sex_Male": "Erkek",
        "sex_Other": "Diğer",
        "search_label": "Klinik bulgu ara (İngilizce HPO terimi; Türkçe sık bulgular da aranır)",
        "search_placeholder": "ör. seizure, hypotonia, nöbet",
        "no_match": "Eşleşen HPO terimi bulunamadı. İngilizce bir terim deneyin veya aşağıdaki sık bulgular listesini kullanın.",
        "sug_common": "Sık bulgular listesinden:",
        "sug_caption": "Önerilen HPO terimleri (profile eklemek için seçin):",
        "sug_more": "Diğer HPO önerileri ({n})",
        "syn_prefix": "eşleşen eşanlamlı",
        "btn_add": "Ekle",
        "btn_added": "Eklendi",
        "quick_label": "Ya da sık bulgulardan seçin (Türkçe veya İngilizce)",
        "quick_placeholder": "Süzmek için yazın, ör. nöbet veya seizure",
        "sec_profile": "2. Hastanın bulguları",
        "no_terms": "Henüz terim eklenmedi. Yukarıdan klinik bulgu arayıp ekleyin.",
        "cnt_present": "Var",
        "cnt_absent": "Yok",
        "cnt_unknown": "Bilinmiyor",
        "btn_clear": "Profili temizle",
        "matched_text_lbl": "Eşleşen metin",
        "status_present": "✅ Var",
        "status_absent": "❌ Yok",
        "status_unknown": "❓ Bilinmiyor",
        "btn_remove": "Kaldır",
        "profile_tip": "İpucu: Bakıp bulmadığınız bulguları \"yok\" olarak işaretleyin. Bu, adayları ayırmaya yardım eder.",
        "sec_results": "3. Aday hastalıklar (ayırıcı destek)",
        "abstain_msg": "Yetersiz fenotip kanıtı (sıralama için en az 2 gözlenen bulgu gereklidir)",
        "abstain_hint": "Adayları görmek için {k} \"var\" bulgu daha ekleyin.",
        "card_summary": "Bulgularınızdan {m} tanesi eşleşiyor · {c} çelişen",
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
    },
}


@st.cache_resource
def load_resources() -> tuple[Ontology, Annotations, Genes, dict[str, Any], dict[str, Any]]:
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    genes = load_genes(DATA_DIR / "genes_to_disease.txt", DATA_DIR / "VERSIONS.json")
    cfg = load_config(CFG_PATH)
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))
    return onto, ann, genes, cfg, versions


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


def _render_sidebar() -> None:
    lang = st.session_state.ui_lang
    with st.sidebar:
        st.header(_t("sb_title"))
        st.button(
            _t("btn_example"),
            key="load_example",
            on_click=_cb_load_example,
            help=_t("example_help"),
            use_container_width=True,
        )
        st.divider()
        st.header(_t("rf_header"))
        st.caption(_t("rf_caption"))
        checked = 0
        for key, label_en, label_tr in RED_FLAG_ITEMS:
            label = label_tr if lang == "TR" else label_en
            if st.checkbox(label, key=key):
                checked += 1
        st.caption(f"{_t('rf_count')}: {checked} / {len(RED_FLAG_ITEMS)}")


def _render_footer(versions: dict[str, Any]) -> None:
    st.divider()
    parts = [f"ARDDS v{__version__}"]
    for fname in ("hp.obo", "phenotype.hpoa", "genes_to_disease.txt"):
        entry = versions.get("files", {}).get(fname, {})
        rel = entry.get("release") or versions.get("release") or "unknown"
        short_sha = str(entry.get("sha256") or "")[:8]
        parts.append(f"{fname} ({rel}, sha256:{short_sha})")
    st.caption(" | ".join(parts))


def _suggestion_row(label_md: str, tid: str, matched_text: str, kind: str, key: str, onto: Ontology) -> None:
    col_txt, col_btn = st.columns([5, 1], vertical_alignment="center")
    with col_txt:
        st.markdown(label_md)
    with col_btn:
        already = onto.canon(tid) in st.session_state.profile_terms
        st.button(
            _t("btn_added") if already else _t("btn_add"),
            key=key,
            disabled=already,
            on_click=_cb_add,
            args=(tid, matched_text, kind),
            use_container_width=True,
        )


def _render_input_section(onto: Ontology) -> Profile:
    lang = st.session_state.ui_lang
    st.subheader(_t("sec_input"))

    query = st.text_input(
        _t("search_label"),
        key="finding_query",
        placeholder=_t("search_placeholder"),
    )

    if query.strip():
        suggestions = search_terms(onto, query, k=10)
        # Common-list hits are shown only when the English HPO search did not already return them
        # (typically for Turkish queries such as "nöbet").
        hpo_ids = {onto.canon(s["id"]) for s in suggestions}
        common_hits = [row for row in match_common(query) if row[1] not in hpo_ids]
        if not common_hits and not suggestions:
            st.info(_t("no_match"))
        if common_hits:
            st.caption(_t("sug_common"))
            for _cat, tid, en, tr in common_hits:
                label = f"**{tr}** · {en} (`{tid}`)" if lang == "TR" else f"**{en}** · {tr} (`{tid}`)"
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
                    st.caption(_t("sug_caption"))
                for sug in suggestions:
                    tid = sug["id"]
                    match_note = (
                        f" — {_t('syn_prefix')}: \"{sug['matched_text']}\""
                        if sug["kind"] == "synonym"
                        else ""
                    )
                    _suggestion_row(
                        f"**{sug['name']}** (`{tid}`){match_note}",
                        tid,
                        sug["matched_text"],
                        sug["kind"],
                        f"add_{tid}",
                        onto,
                    )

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

    with st.expander(_t("ctx_title"), expanded=False):
        c_age, c_sex = st.columns(2)
        with c_age:
            st.text_input(
                _t("age_label"),
                key="patient_age",
                placeholder=_t("age_placeholder"),
            )
        with c_sex:
            st.selectbox(
                _t("sex_label"),
                options=SEX_OPTIONS,
                format_func=lambda opt, _l=lang: UI_TEXT[_l][f"sex_{opt}"],
                key="patient_sex",
            )

    terms = st.session_state.profile_terms
    st.subheader(f"{_t('sec_profile')} ({len(terms)})")
    if not terms:
        st.info(_t("no_terms"))
    else:
        n_pres = sum(1 for m in terms.values() if m["status"] == "present")
        n_abs = sum(1 for m in terms.values() if m["status"] == "absent")
        n_unk = sum(1 for m in terms.values() if m["status"] == "unknown")
        c_cnt, c_clr = st.columns([3, 1], vertical_alignment="center")
        with c_cnt:
            st.caption(
                f"✅ {_t('cnt_present')}: {n_pres} · ❌ {_t('cnt_absent')}: {n_abs} · "
                f"❓ {_t('cnt_unknown')}: {n_unk}"
            )
        with c_clr:
            st.button(_t("btn_clear"), key="clear_profile", on_click=_cb_clear, use_container_width=True)

        for tid in list(terms.keys()):
            meta = terms[tid]
            term_name = onto.terms.get(tid, {}).get("name", tid)
            tr_label = BY_ID[tid][3] if (lang == "TR" and tid in BY_ID) else ""
            with st.container(border=True):
                col_name, col_rm = st.columns([6, 1], vertical_alignment="center")
                with col_name:
                    line = f"**{term_name}** `{tid}`"
                    if tr_label:
                        line += f"  \n{tr_label}"
                    elif fold(meta["matched_text"]) != fold(term_name):
                        line += f"  \n{_t('matched_text_lbl')}: _{meta['matched_text']}_"
                    st.markdown(line)
                with col_rm:
                    st.button(
                        "✕",
                        key=f"remove_{tid}",
                        on_click=_remove_term,
                        args=(tid,),
                        help=_t("btn_remove"),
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
        st.caption(_t("profile_tip"))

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


def _render_candidate(cand: dict[str, Any], delta_tag: str, profile: Profile, ann: Annotations, onto: Ontology, genes: Genes) -> None:
    dis_id = cand["disease_id"]
    exp = explain(profile, dis_id, ann, onto)
    ginfo = genes.for_disease(dis_id)

    if delta_tag == "new":
        delta_tag = _t("delta_new")
    badge = f" [{delta_tag}]" if delta_tag else ""
    tied = cand.get("tied_with", 1)
    tie_tag = f" · {_t('tie_badge').format(n=tied)}" if tied > 1 else ""
    header = f"#{cand['rank']} — {cand['name']} ({dis_id}){badge}{tie_tag}"
    with st.expander(header, expanded=False):
        st.caption(_t("card_summary").format(m=len(exp["matched"]), c=len(exp["conflicting"])))

        st.markdown(f"**{_t('hdr_matched')}**")
        if not exp["matched"]:
            st.write(_t("none_txt"))
        else:
            for m in exp["matched"]:
                p_lbl = _term_label(onto, m["patient"])
                if m["match"] == "exact":
                    st.markdown(f"- ✅ {p_lbl} — {_t('match_exact')}")
                else:
                    d_lbl = _term_label(onto, m["disease"])
                    st.markdown(f"- 🔗 {p_lbl} → {d_lbl} — {_t('match_broader')}")

        st.markdown(f"**{_t('hdr_conflicting')}**")
        if not exp["conflicting"]:
            st.write(_t("none_txt"))
        else:
            for c in exp["conflicting"]:
                c_lbl = _term_label(onto, c["term"])
                reason = UI_TEXT[st.session_state.ui_lang].get(f"conf_{c['reason']}", c["reason"])
                st.markdown(f"- ⚠️ {c_lbl} — {reason}")

        st.markdown(f"**{_t('hdr_not_recorded')}**")
        st.caption(_t("hdr_not_recorded_help"))
        if not exp["not_recorded"]:
            st.write(_t("none_txt"))
        else:
            for nr in exp["not_recorded"]:
                nr_lbl = _term_label(onto, nr["term"])
                st.markdown(f"- {nr_lbl} ({_t('ref_freq')}: {nr['freq']:.2f})")

        st.markdown(f"**{_t('hdr_genes')}**")
        if not ginfo["genes"]:
            st.write(_t("none_txt"))
        else:
            for g in ginfo["genes"]:
                st.markdown(f"- **{g['symbol']}** — {g['source']}, {g['version']}")
        st.caption(f"{_t('test_guidance')}: {_t('test_note_display')}")


def _render_results_section(
    profile: Profile,
    ann: Annotations,
    onto: Ontology,
    genes: Genes,
    cfg: dict[str, Any],
) -> None:
    st.subheader(_t("sec_results"))
    result = rank(profile, ann, onto, cfg, k=5)
    sig = _profile_signature(profile)

    if result["abstain"]:
        st.session_state.prev_ranks = {}
        st.session_state.last_deltas = {}
        st.session_state.prev_profile_sig = sig
        st.info(_t("abstain_msg"))
        st.caption(_t("abstain_hint").format(k=max(1, 2 - len(profile.observed))))
        st.caption(_t("not_excluded"))
        return

    if sig != st.session_state.prev_profile_sig:
        deltas = _compute_rank_deltas(st.session_state.prev_ranks, result["candidates"])
        st.session_state.last_deltas = deltas
        st.session_state.prev_ranks = {
            c["disease_id"]: c["rank"] for c in result["candidates"]
        }
        st.session_state.prev_profile_sig = sig
    else:
        deltas = st.session_state.last_deltas

    st.caption(_t("not_excluded"))
    max_tied = max((c.get("tied_with", 1) for c in result["candidates"]), default=1)
    if max_tied > 1:
        st.warning(_t("tie_warning").format(n=max_tied))
    for cand in result["candidates"]:
        _render_candidate(cand, deltas.get(cand["disease_id"], ""), profile, ann, onto, genes)

    with st.popover(_t("legend_title"), use_container_width=True):
        st.markdown(_t("legend_body"))


def main() -> None:
    st.set_page_config(page_title="ARDDS", page_icon="🧬", layout="wide")
    _init_session_state()
    onto, ann, genes, cfg, versions = load_resources()

    col_warn, col_lang = st.columns([5, 1], vertical_alignment="center")
    with col_warn:
        st.warning(_t("disclaimer_top"))
    with col_lang:
        if st.button(_t("lang_button"), key="toggle_lang", use_container_width=True):
            st.session_state.ui_lang = "TR" if st.session_state.ui_lang == "EN" else "EN"
            st.rerun()

    st.title(_t("title"))
    st.caption(_t("subtitle"))
    with st.expander(_t("howto_title"), expanded=not st.session_state.profile_terms):
        st.markdown(_t("howto_body"))

    _render_sidebar()
    col_in, col_out = st.columns([11, 10], gap="large")
    with col_in:
        profile = _render_input_section(onto)
    with col_out:
        _render_results_section(profile, ann, onto, genes, cfg)
    _render_footer(versions)


if __name__ == "__main__":
    main()
