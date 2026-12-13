import pytest


@pytest.fixture(autouse=True)
def _ai_off_unless_requested(monkeypatch):
    """Tests run with the assistant OFF and ignore any local .env, unless a test turns it on."""
    for var in (
        "ARDDS_AI_ENABLED",
        "ARDDS_LLM_PROVIDER",
        "ARDDS_LLM_MODEL",
        "ARDDS_LLM_BASE_URL",
        "ANTHROPIC_API_KEY",
        "OPENAI_API_KEY",
    ):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("ARDDS_DISABLE_DOTENV", "1")
