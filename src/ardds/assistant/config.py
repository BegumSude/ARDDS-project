"""Environment-based settings for the optional AI assistant.

AI is OFF unless ARDDS_AI_ENABLED is set to 1/true/yes. Even when enabled, nothing is sent
to an LLM provider until a key (and, for OpenAI-compatible servers, a model) is configured.
Secrets are only ever read from the environment or a local, untracked .env file.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

TRUTHY = {"1", "true", "yes", "on"}

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"
DEFAULT_ANTHROPIC_BASE_URL = "https://api.anthropic.com"
DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"
SUPPORTED_PROVIDERS = ("anthropic", "openai")


@dataclass(frozen=True)
class AIConfig:
    enabled: bool
    provider: str
    model: str
    api_key: str | None
    base_url: str
    timeout_s: float
    max_tokens: int
    phenopacket_summary: Path | None

    @property
    def key_env_name(self) -> str:
        return "ANTHROPIC_API_KEY" if self.provider == "anthropic" else "OPENAI_API_KEY"

    def connection_problem(self) -> str | None:
        """Why no model can be called, or None when the provider is fully configured."""
        if not self.enabled:
            return "disabled"
        if self.provider not in SUPPORTED_PROVIDERS:
            return "unknown_provider"
        if not self.api_key:
            return "missing_key"
        if not self.model:
            return "missing_model"
        return None

    def __repr__(self) -> str:  # never print the key
        masked = "set" if self.api_key else "missing"
        return (
            f"AIConfig(enabled={self.enabled}, provider={self.provider!r}, model={self.model!r}, "
            f"api_key={masked}, base_url={self.base_url!r})"
        )


def read_dotenv(path: Path) -> dict[str, str]:
    """Minimal KEY=VALUE reader for a local .env file (no extra dependency)."""
    values: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return values
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):]
        key, _, value = line.partition("=")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def load_ai_config(env: Mapping[str, str] | None = None, dotenv_path: Path | None = None) -> AIConfig:
    """Build the config. Real environment variables win over values from the .env file."""
    merged: dict[str, str] = {}
    source_env = os.environ if env is None else env
    if dotenv_path is not None and not str(source_env.get("ARDDS_DISABLE_DOTENV", "")).lower() in TRUTHY:
        merged.update(read_dotenv(dotenv_path))
    merged.update({k: v for k, v in source_env.items() if v is not None})

    enabled = str(merged.get("ARDDS_AI_ENABLED", "")).strip().lower() in TRUTHY
    provider = str(merged.get("ARDDS_LLM_PROVIDER", "anthropic")).strip().lower() or "anthropic"

    if provider == "anthropic":
        api_key = merged.get("ANTHROPIC_API_KEY") or None
        model = merged.get("ARDDS_LLM_MODEL") or DEFAULT_ANTHROPIC_MODEL
        base_url = merged.get("ARDDS_LLM_BASE_URL") or DEFAULT_ANTHROPIC_BASE_URL
    else:
        api_key = merged.get("OPENAI_API_KEY") or None
        # No default model for OpenAI-compatible servers: the name depends on the server.
        model = merged.get("ARDDS_LLM_MODEL") or ""
        base_url = merged.get("ARDDS_LLM_BASE_URL") or DEFAULT_OPENAI_BASE_URL

    try:
        timeout_s = float(merged.get("ARDDS_LLM_TIMEOUT", "45"))
    except ValueError:
        timeout_s = 45.0
    try:
        max_tokens = int(merged.get("ARDDS_LLM_MAX_TOKENS", "2000"))
    except ValueError:
        max_tokens = 2000

    pp = merged.get("ARDDS_PHENOPACKET_SUMMARY")
    return AIConfig(
        enabled=enabled,
        provider=provider,
        model=model.strip(),
        api_key=api_key.strip() if api_key else None,
        base_url=base_url.rstrip("/"),
        timeout_s=timeout_s,
        max_tokens=max_tokens,
        phenopacket_summary=Path(pp) if pp else None,
    )
