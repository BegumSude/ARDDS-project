"""Streamlit panel for the optional AI clinical assistant.

Rendered only when ARDDS_AI_ENABLED=1. All clinical logic lives in `ardds.assistant`; this module
only draws it and keeps the per-browser-session chat state (st.session_state, never module globals).
"""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

from ardds.assistant.alerts import Alert, build_alerts, render_alert
from ardds.assistant.config import AIConfig
from ardds.assistant.context import CaseContext
from ardds.assistant.service import AssistantReply, AssistantService

STATE_KEYS = ("ai_chat", "ai_alert_expl", "ai_cache", "ai_pending")

TEXT: dict[str, dict[str, str]] = {
    "EN": {
        "toggle_open": "AI assistant",
        "toggle_close": "Hide assistant",
        "title": "Clinical assistant",
        "subtitle": "Explains the ARDDS result. It does not diagnose and cannot change the ranking.",
        "connected": "Connected",
        "not_connected": "Not connected",
        "nc_missing_key": "No model connected: {key} is not set. Add it to .env (see .env.example) and restart. Rule-based alerts below work without a model.",
        "nc_missing_model": "No model connected: set ARDDS_LLM_MODEL for the OpenAI-compatible provider. Rule-based alerts below work without a model.",
        "nc_unknown_provider": "No model connected: ARDDS_LLM_PROVIDER must be 'anthropic' or 'openai'. Rule-based alerts below work without a model.",
        "alerts_title": "Clinical alerts",
        "alerts_tag": "rule-based",
        "alerts_none": "No alerts for this session.",
        "level_attention": "Attention",
        "level_caution": "Caution",
        "level_info": "Note",
        "btn_explain": "Explain alerts with AI",
        "explaining": "Explaining alerts…",
        "chat_title": "Ask about this session",
        "suggest_caption": "Suggested questions",
        "placeholder": "Ask about this case…",
        "placeholder_off": "Connect a model to ask questions",
        "thinking": "Reading the session and sources…",
        "sources": "Sources ({n})",
        "no_sources": "No source was cited for this answer; treat it with extra care.",
        "w_fabricated_citation": "A citation that does not match any retrieved source was removed.",
        "w_unverified_identifier": "An identifier not found in ARDDS sources was removed.",
        "blocked": "The model's answer used percentages or probability wording, which ARDDS does not display. Please rephrase the question.",
        "error": "The assistant could not answer. The ranking above is unaffected.",
        "refused_tag": "ARDDS safety rule",
        "stale": "Answered for an earlier version of the profile.",
        "footer": "AI text can be wrong. Check each statement against its sources; the physician decides.",
        "clear_chat": "Clear conversation",
        "q_why_first": "Why is #1 ranked first?",
        "q_contrib": "Which findings contributed most to this ranking?",
        "q_top_two": "What differentiates the top two candidates?",
        "q_missing": "What additional findings should I investigate?",
        "q_insufficient": "Why is the evidence insufficient?",
        "q_red_flags": "Can you explain the red-flag warnings?",
    },
    "TR": {
        "toggle_open": "AI asistan",
        "toggle_close": "Asistanı gizle",
        "title": "Klinik asistan",
        "subtitle": "ARDDS sonucunu açıklar. Tanı koymaz ve sıralamayı değiştiremez.",
        "connected": "Bağlı",
        "not_connected": "Bağlı değil",
        "nc_missing_key": "Bağlı model yok: {key} tanımlı değil. .env dosyasına ekleyip yeniden başlatın (.env.example'a bakın). Aşağıdaki kural tabanlı uyarılar modelsiz çalışır.",
        "nc_missing_model": "Bağlı model yok: OpenAI uyumlu sağlayıcı için ARDDS_LLM_MODEL tanımlayın. Aşağıdaki kural tabanlı uyarılar modelsiz çalışır.",
        "nc_unknown_provider": "Bağlı model yok: ARDDS_LLM_PROVIDER 'anthropic' veya 'openai' olmalı. Aşağıdaki kural tabanlı uyarılar modelsiz çalışır.",
        "alerts_title": "Klinik uyarılar",
        "alerts_tag": "kural tabanlı",
        "alerts_none": "Bu oturum için uyarı yok.",
        "level_attention": "Dikkat",
        "level_caution": "Uyarı",
        "level_info": "Not",
        "btn_explain": "Uyarıları AI ile açıkla",
        "explaining": "Uyarılar açıklanıyor…",
        "chat_title": "Bu oturum hakkında sorun",
        "suggest_caption": "Önerilen sorular",
        "placeholder": "Bu vaka hakkında sorun…",
        "placeholder_off": "Soru sormak için bir model bağlayın",
        "thinking": "Oturum ve kaynaklar okunuyor…",
        "sources": "Kaynaklar ({n})",
        "no_sources": "Bu yanıtta kaynak gösterilmedi; ekstra dikkatle değerlendirin.",
        "w_fabricated_citation": "Alınan kaynaklarla eşleşmeyen bir atıf kaldırıldı.",
        "w_unverified_identifier": "ARDDS kaynaklarında bulunmayan bir tanımlayıcı kaldırıldı.",
        "blocked": "Modelin yanıtı yüzde veya olasılık ifadesi içeriyordu; ARDDS bunları göstermez. Lütfen soruyu farklı sorun.",
        "error": "Asistan yanıt veremedi. Yukarıdaki sıralama etkilenmedi.",
        "refused_tag": "ARDDS güvenlik kuralı",
        "stale": "Profilin önceki bir hâli için yanıtlandı.",
        "footer": "AI metni hatalı olabilir. Her ifadeyi kaynağıyla kontrol edin; karar hekime aittir.",
        "clear_chat": "Sohbeti temizle",
        "q_why_first": "1. aday neden ilk sırada?",
        "q_contrib": "Bu sıralamaya en çok hangi bulgular katkı verdi?",
        "q_top_two": "İlk iki adayı ne ayırıyor?",
        "q_missing": "Başka hangi bulguları değerlendirmeliyim?",
        "q_insufficient": "Kanıt neden yetersiz?",
        "q_red_flags": "Kırmızı bayrak uyarılarını açıklar mısın?",
    },
}


def _t(lang: str, key: str) -> str:
    return TEXT.get(lang, TEXT["EN"])[key]


def _esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def reset_assistant_state() -> None:
    """Forget everything the assistant holds for this browser session (new patient/case)."""
    for key in STATE_KEYS:
        st.session_state.pop(key, None)


def _queue_question(q: str) -> None:
    st.session_state.ai_pending = q


def _suggested_questions(ctx: CaseContext, lang: str) -> list[str]:
    if ctx.abstain:
        keys = ["q_insufficient", "q_missing"]
    else:
        keys = ["q_why_first", "q_contrib", "q_top_two" if len(ctx.candidates) >= 2 else "q_missing", "q_missing"]
    if ctx.red_flags:
        keys.append("q_red_flags")
    seen: list[str] = []
    for k in keys:
        if k not in seen:
            seen.append(k)
    return [_t(lang, k) for k in seen]


def _reply_to_message(reply: AssistantReply, lang: str, fingerprint: str) -> dict[str, Any]:
    return {
        "role": "assistant",
        "status": reply.status,
        "text": reply.text,
        "sources": [{"sid": s.sid, "title": s.title, "citation": s.citation} for s in reply.sources],
        "warnings": list(reply.warnings),
        "detail": reply.detail,
        "fp": fingerprint,
    }


def _render_reply(msg: dict[str, Any], lang: str, current_fp: str) -> None:
    status = msg.get("status")
    if status == "ok":
        st.markdown(msg["text"])
        srcs = msg.get("sources") or []
        if srcs:
            items = "".join(
                f'<div class="ai-src"><span class="sid">{_esc(s["sid"])}</span>'
                f'<span><b>{_esc(s["title"])}</b><br><span class="cit">{_esc(s["citation"])}</span></span></div>'
                for s in srcs
            )
            st.markdown(
                f'<details class="ai-srcs"><summary>{_esc(_t(lang, "sources").format(n=len(srcs)))}</summary>{items}</details>',
                unsafe_allow_html=True,
            )
        notes = [_t(lang, f"w_{w}") for w in msg.get("warnings", []) if w in ("fabricated_citation", "unverified_identifier")]
        if not srcs:
            notes.append(_t(lang, "no_sources"))
        if notes:
            st.markdown(f'<div class="ai-warn">{_esc(" ".join(notes))}</div>', unsafe_allow_html=True)
    elif status == "refused":
        st.markdown(
            f'<div class="ai-refused"><span class="tag">{_esc(_t(lang, "refused_tag"))}</span>{_esc(msg["text"])}</div>',
            unsafe_allow_html=True,
        )
    elif status == "blocked":
        st.markdown(f'<div class="ai-error">{_esc(_t(lang, "blocked"))}</div>', unsafe_allow_html=True)
    else:
        detail = f'<div class="ai-detail">{_esc(msg.get("detail", ""))}</div>' if msg.get("detail") else ""
        st.markdown(f'<div class="ai-error">{_esc(_t(lang, "error"))}{detail}</div>', unsafe_allow_html=True)
    if msg.get("fp") and msg["fp"] != current_fp:
        st.markdown(f'<div class="ai-stale">{_esc(_t(lang, "stale"))}</div>', unsafe_allow_html=True)


def _render_alerts(alerts: list[Alert], lang: str, red_flag_labels: dict[str, str]) -> None:
    head = (
        f'<div class="ai-h"><span>{_esc(_t(lang, "alerts_title"))}</span>'
        f'<span class="ai-count">{len(alerts)}</span><span class="ai-tag">{_esc(_t(lang, "alerts_tag"))}</span></div>'
    )
    if not alerts:
        st.markdown(head + f'<div class="ai-empty">{_esc(_t(lang, "alerts_none"))}</div>', unsafe_allow_html=True)
        return
    cards = []
    for a in alerts:
        title, body = render_alert(a, lang, red_flag_labels)
        cards.append(
            f'<div class="ai-alert {a.level}" role="note">'
            f'<div class="ai-alert-top"><span class="lvl">{_esc(_t(lang, "level_" + a.level))}</span>'
            f'<span class="ttl">{_esc(title)}</span></div><div class="body">{_esc(body)}</div></div>'
        )
    st.markdown(head + f'<div class="ai-alerts">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_assistant_panel(
    ctx: CaseContext,
    service: AssistantService,
    cfg: AIConfig,
    lang: str,
    red_flag_labels: dict[str, str],
) -> None:
    fp = ctx.fingerprint
    alerts = build_alerts(ctx)
    chat: list[dict[str, Any]] = st.session_state.setdefault("ai_chat", [])
    cache: dict[str, Any] = st.session_state.setdefault("ai_cache", {})
    problem = cfg.connection_problem()

    with st.container(key="card_ai"):
        status_html = (
            f'<span class="ai-status on"><span class="dot"></span>{_esc(_t(lang, "connected"))} · {_esc(cfg.provider)}</span>'
            if service.connected
            else f'<span class="ai-status"><span class="dot"></span>{_esc(_t(lang, "not_connected"))}</span>'
        )
        st.markdown(
            '<div class="ai-head"><div class="ai-mark">AI</div><div class="ai-head-txt">'
            f'<div class="ai-title">{_esc(_t(lang, "title"))}{status_html}</div>'
            f'<div class="ai-sub">{_esc(_t(lang, "subtitle"))}</div></div></div>',
            unsafe_allow_html=True,
        )
        if problem and problem != "disabled":
            st.markdown(
                f'<div class="ai-nc">{_esc(_t(lang, "nc_" + problem).format(key=cfg.key_env_name))}</div>',
                unsafe_allow_html=True,
            )

        # 1) Rule-based alerts (always available) + optional AI explanation
        _render_alerts(alerts, lang, red_flag_labels)
        expl_store: dict[str, Any] = st.session_state.setdefault("ai_alert_expl", {})
        expl_key = f"{fp}|{lang}"
        if alerts:
            clicked = st.button(
                _t(lang, "btn_explain"),
                key="ai_explain_alerts",
                icon=":material/auto_awesome:",
                disabled=not service.connected,
                use_container_width=True,
            )
            if clicked and expl_key not in expl_store:
                with st.spinner(_t(lang, "explaining")):
                    reply = service.explain_alerts(ctx, alerts, lang)
                expl_store[expl_key] = _reply_to_message(reply, lang, fp)
            if expl_key in expl_store:
                with st.container(key="ai_alert_expl_box"):
                    _render_reply(expl_store[expl_key], lang, fp)

        # 2) Conversation
        st.markdown(f'<div class="ai-h ai-h2"><span>{_esc(_t(lang, "chat_title"))}</span></div>', unsafe_allow_html=True)
        history_box = st.container(key="ai_history")

        if not chat:
            st.markdown(f'<div class="ai-sug-cap">{_esc(_t(lang, "suggest_caption"))}</div>', unsafe_allow_html=True)
            with st.container(key="ai_suggestions"):
                for i, q in enumerate(_suggested_questions(ctx, lang)):
                    st.button(
                        q,
                        key=f"ai_sug_{i}",
                        on_click=_queue_question,
                        args=(q,),
                        disabled=not service.connected,
                        use_container_width=True,
                    )

        typed = st.chat_input(
            _t(lang, "placeholder") if service.connected else _t(lang, "placeholder_off"),
            key="ai_question",
            disabled=not service.connected,
        )
        question = typed or st.session_state.pop("ai_pending", None)

        with history_box:
            if question:
                chat.append({"role": "user", "text": question, "fp": fp})
                cache_key = f"{fp}|{lang}|{question.strip().lower()}"
                if cache_key in cache:
                    chat.append(dict(cache[cache_key]))
                else:
                    history = [
                        (m["role"], m["text"])
                        for m in chat[:-1]
                        if m.get("fp") == fp and (m["role"] == "user" or m.get("status") == "ok")
                    ]
                    with st.spinner(_t(lang, "thinking")):
                        reply = service.answer(ctx, question, lang, alerts, history)
                    msg = _reply_to_message(reply, lang, fp)
                    if reply.status in ("ok", "refused"):
                        cache[cache_key] = msg
                    chat.append(msg)
            for msg in chat:
                with st.chat_message(msg["role"], avatar=":material/person:" if msg["role"] == "user" else ":material/clinical_notes:"):
                    if msg["role"] == "user":
                        st.markdown(f'<span class="ai-user-marker"></span>{_esc(msg["text"])}', unsafe_allow_html=True)
                    else:
                        _render_reply(msg, lang, fp)

        if chat:
            st.button(_t(lang, "clear_chat"), key="ai_clear_chat", on_click=reset_assistant_state, icon=":material/restart_alt:")
        st.markdown(f'<div class="ai-foot">{_esc(_t(lang, "footer"))}</div>', unsafe_allow_html=True)
