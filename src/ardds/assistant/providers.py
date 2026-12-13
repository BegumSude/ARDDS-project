"""Replaceable LLM clients. Standard library HTTP only, so requirements.txt stays unchanged.

A provider exposes one method, `complete(system, messages, max_tokens) -> str`. Any network,
HTTP or format problem is raised as ProviderError so callers can show an error state instead
of crashing. Nothing here runs unless the assistant is enabled and a key is configured.
"""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from typing import Protocol, Sequence

from ardds.assistant.config import AIConfig

ANTHROPIC_VERSION = "2023-06-01"
FALLBACK_BETA = "server-side-fallback-2026-07-01"
# Models that accept the server-side `fallbacks: "default"` setting.
FALLBACK_MODELS = {"claude-sonnet-5-5", "claude-opus-5-5", "claude-opus-5", "claude-fable-5-2", "claude-fable-5-1"}


class ProviderError(RuntimeError):
    """Raised for any failure talking to the model; message is safe to show (no secrets)."""


class LLMProvider(Protocol):
    name: str
    model: str

    def complete(self, system: str, messages: Sequence[dict[str, str]], max_tokens: int) -> str: ...


def _post_json(url: str, headers: dict[str, str], body: dict, timeout_s: float) -> dict:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("content-type", "application/json")
    for k, v in headers.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
        except Exception:  # noqa: BLE001 - best effort only
            pass
        raise ProviderError(f"HTTP {exc.code} from model provider. {detail}".strip()) from None
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as exc:
        raise ProviderError(f"Could not reach model provider: {getattr(exc, 'reason', exc)}") from None
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        raise ProviderError("Model provider returned a response that is not JSON.") from None


class AnthropicProvider:
    name = "anthropic"

    def __init__(self, api_key: str, model: str, base_url: str, timeout_s: float) -> None:
        self._api_key = api_key
        self.model = model
        self._base_url = base_url
        self._timeout_s = timeout_s

    def complete(self, system: str, messages: Sequence[dict[str, str]], max_tokens: int) -> str:
        # Current Claude models reject non-default sampling settings (temperature/top_p), and
        # thinking is on by default; low effort keeps a short explanation fast and cheap.
        # max_tokens covers thinking plus the visible answer.
        body = {
            "model": self.model,
            "max_tokens": max_tokens,
            "output_config": {"effort": "low"},
            "system": system,
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
        }
        headers = {"x-api-key": self._api_key, "anthropic-version": ANTHROPIC_VERSION}
        if self.model in FALLBACK_MODELS:
            # If the model declines on safety grounds, the API re-runs the request on a fallback model.
            headers["anthropic-beta"] = FALLBACK_BETA
            body["fallbacks"] = "default"
        out = _post_json(f"{self._base_url}/v1/messages", headers, body, self._timeout_s)
        stop = out.get("stop_reason")
        if stop == "refusal":
            raise ProviderError("The model declined to answer this request.")
        parts = [b.get("text", "") for b in out.get("content", []) if b.get("type") == "text"]
        text = "".join(parts).strip()
        if not text:
            if stop == "max_tokens":
                raise ProviderError("The answer hit the token limit before any text; raise ARDDS_LLM_MAX_TOKENS.")
            raise ProviderError("Model returned an empty answer.")
        return text


class OpenAICompatibleProvider:
    """Works with the OpenAI API and servers that copy its chat-completions format."""

    name = "openai"

    def __init__(self, api_key: str, model: str, base_url: str, timeout_s: float) -> None:
        self._api_key = api_key
        self.model = model
        self._base_url = base_url
        self._timeout_s = timeout_s

    def complete(self, system: str, messages: Sequence[dict[str, str]], max_tokens: int) -> str:
        body = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": 0,
            "messages": [{"role": "system", "content": system}]
            + [{"role": m["role"], "content": m["content"]} for m in messages],
        }
        headers = {"authorization": f"Bearer {self._api_key}"}
        out = _post_json(f"{self._base_url}/chat/completions", headers, body, self._timeout_s)
        try:
            text = (out["choices"][0]["message"]["content"] or "").strip()
        except (KeyError, IndexError, TypeError):
            raise ProviderError("Model provider returned an unexpected response format.") from None
        if not text:
            raise ProviderError("Model returned an empty answer.")
        return text


def build_provider(cfg: AIConfig) -> LLMProvider | None:
    """Return a ready provider, or None when the config does not allow calling a model."""
    if cfg.connection_problem() is not None:
        return None
    assert cfg.api_key is not None
    if cfg.provider == "anthropic":
        return AnthropicProvider(cfg.api_key, cfg.model, cfg.base_url, cfg.timeout_s)
    return OpenAICompatibleProvider(cfg.api_key, cfg.model, cfg.base_url, cfg.timeout_s)
