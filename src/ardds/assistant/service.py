"""AssistantService: the only entry point the UI uses.

Stateless by design. Conversation history lives in the caller's per-session storage and is
passed in on every call, so two physicians (or two patients) never share anything here.
The model is only called for an explicit request; refusals and missing configuration are
answered locally without any network traffic.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from ardds.assistant.alerts import Alert
from ardds.assistant.context import CaseContext
from ardds.assistant.guard import REFUSALS, classify_question, validate_answer
from ardds.assistant.knowledge import KnowledgeBase, Source
from ardds.assistant.prompts import serialise_alerts, serialise_context, serialise_sources, system_prompt
from ardds.assistant.providers import LLMProvider, ProviderError

MAX_HISTORY_TURNS = 6  # previous messages (user + assistant) sent along for follow-up questions

ALERT_EXPLAIN_REQUEST = (
    "Explain the rule-based alerts listed above to the physician, most important first. For each alert, "
    "say what in this session triggered it and what it means for reading the candidate list. "
    "If there are no alerts, say so in one sentence."
)


@dataclass(frozen=True)
class AssistantReply:
    status: str  # ok | refused | not_connected | error | blocked
    text: str
    sources: tuple[Source, ...] = ()
    warnings: tuple[str, ...] = ()
    detail: str = ""


class AssistantService:
    def __init__(self, provider: LLMProvider | None, kb: KnowledgeBase, max_tokens: int = 2000) -> None:
        self._provider = provider
        self._kb = kb
        self._max_tokens = max_tokens

    @property
    def connected(self) -> bool:
        return self._provider is not None

    def _call(
        self,
        ctx: CaseContext,
        request: str,
        lang: str,
        alerts: Sequence[Alert],
        history: Sequence[tuple[str, str]],
        include_red_flags: bool = False,
    ) -> AssistantReply:
        if self._provider is None:
            return AssistantReply("not_connected", "")

        sources = self._kb.retrieve(ctx, request, include_red_flags=include_red_flags)
        payload = "\n\n".join(
            [
                serialise_context(ctx),
                serialise_alerts(alerts),
                serialise_sources(sources),
                f"PHYSICIAN QUESTION\n{request}",
            ]
        )
        messages = [{"role": r, "content": t} for r, t in list(history)[-MAX_HISTORY_TURNS:] if r in ("user", "assistant") and t]
        messages.append({"role": "user", "content": payload})

        try:
            raw = self._provider.complete(system_prompt(lang), messages, self._max_tokens)
        except ProviderError as exc:
            return AssistantReply("error", "", detail=str(exc))
        except Exception as exc:  # noqa: BLE001 - a broken provider must never take the app down
            return AssistantReply("error", "", detail=f"Unexpected provider failure: {type(exc).__name__}")

        checked = validate_answer(raw, sources, ctx.known_identifiers())
        if checked.blocked:
            return AssistantReply("blocked", "", warnings=checked.warnings)
        by_id = {s.sid: s for s in sources}
        return AssistantReply(
            "ok",
            checked.text,
            sources=tuple(by_id[sid] for sid in checked.cited),
            warnings=checked.warnings,
        )

    def answer(
        self,
        ctx: CaseContext,
        question: str,
        lang: str = "EN",
        alerts: Sequence[Alert] = (),
        history: Sequence[tuple[str, str]] = (),
    ) -> AssistantReply:
        category = classify_question(question)
        if category != "ok":
            texts = REFUSALS.get(lang, REFUSALS["EN"])
            return AssistantReply("refused", texts[category], detail=category)
        return self._call(ctx, question.strip(), lang, alerts, history)

    def explain_alerts(self, ctx: CaseContext, alerts: Sequence[Alert], lang: str = "EN") -> AssistantReply:
        return self._call(ctx, ALERT_EXPLAIN_REQUEST, lang, alerts, (), include_red_flags=True)
