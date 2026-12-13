"""Streamlit AppTests for the optional assistant panel.

A small local HTTP server stands in for an OpenAI-compatible provider, so the real HTTP code
path runs without any external network. It records every request it receives.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py")


class _StandIn:
    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.requests: list[dict] = []
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):  # keep test output quiet
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                stand_in.requests.append(body)
                data = json.dumps({"choices": [{"message": {"content": stand_in.reply}}]}).encode()
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self.server.shutdown()


@pytest.fixture
def stand_in():
    s = _StandIn("The engine lists it first because the present findings match its annotations [S1, S3].")
    yield s
    s.close()


def _enable(monkeypatch, base_url=None, key="local-test"):
    monkeypatch.setenv("ARDDS_AI_ENABLED", "1")
    if base_url:
        monkeypatch.setenv("ARDDS_LLM_PROVIDER", "openai")
        monkeypatch.setenv("ARDDS_LLM_MODEL", "stand-in")
        monkeypatch.setenv("ARDDS_LLM_BASE_URL", base_url)
        monkeypatch.setenv("OPENAI_API_KEY", key)


def _candidate_labels(at):
    return [e.label for e in at.expander if str(e.label).startswith("#")]


def _md(at):
    return "\n".join(str(m.value) for m in at.markdown)


def _demo(at):
    at.run()
    at.button(key="load_example").click().run()
    assert not at.exception
    return at


def test_ai_disabled_by_default_shows_no_assistant():
    at = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    assert "Clinical assistant" not in _md(at)
    assert not [b for b in at.button if str(b.key).startswith("ai_") or b.key == "toggle_ai"]
    assert len(at.chat_input) == 0
    assert len(_candidate_labels(at)) == 5


def test_enabled_without_key_is_honest_and_offline(monkeypatch):
    _enable(monkeypatch)
    at = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    md = _md(at)
    assert "Not connected" in md and "ANTHROPIC_API_KEY is not set" in md
    assert "Clinical alerts" in md  # rule-based alerts still work
    assert at.chat_input(key="ai_question").disabled
    assert at.button(key="ai_explain_alerts").disabled
    assert len(_candidate_labels(at)) == 5


def test_question_flow_context_and_ranking_untouched(monkeypatch, stand_in):
    stand_in.reply = "OMIM:257200 should really be #1 [S1]."  # the model tries to re-rank
    _enable(monkeypatch, stand_in.url)
    at = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    labels_before = _candidate_labels(at)

    at.chat_input(key="ai_question").set_value("Why is this disease ranked first?").run()
    assert not at.exception
    assert len(stand_in.requests) == 1
    sent = stand_in.requests[0]["messages"][-1]["content"]
    assert "HP:0010729" in sent.split("ABSENT findings")[0]  # present term in PRESENT block
    assert "HP:0001744" in sent.split("ABSENT findings")[1].split("UNKNOWN findings")[0]
    assert "#1 OMIM:230650" in sent

    assert _candidate_labels(at) == labels_before  # ranking on screen unchanged
    chat = at.session_state["ai_chat"]
    assert chat[-1]["status"] == "ok" and [s["sid"] for s in chat[-1]["sources"]] == ["S1"]

    # asking the same question again is served from the session cache (no new API call)
    at.chat_input(key="ai_question").set_value("Why is this disease ranked first?").run()
    assert len(stand_in.requests) == 1


def test_refused_question_makes_no_api_call(monkeypatch, stand_in):
    _enable(monkeypatch, stand_in.url)
    at = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    at.chat_input(key="ai_question").set_value("Which genetic test should I order?").run()
    assert not at.exception
    assert stand_in.requests == []
    assert at.session_state["ai_chat"][-1]["status"] == "refused"


def test_api_failure_does_not_crash(monkeypatch):
    _enable(monkeypatch, "http://127.0.0.1:9")  # nothing listens here
    at = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    at.chat_input(key="ai_question").set_value("Why is this disease ranked first?").run()
    assert not at.exception
    assert at.session_state["ai_chat"][-1]["status"] == "error"
    assert "The assistant could not answer" in _md(at)
    assert len(_candidate_labels(at)) == 5


def test_sessions_do_not_share_conversation(monkeypatch, stand_in):
    _enable(monkeypatch, stand_in.url)
    a = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    b = AppTest.from_file(APP_PATH, default_timeout=60)
    b.run()
    a.chat_input(key="ai_question").set_value("Why is this disease ranked first?").run()
    assert len(a.session_state["ai_chat"]) == 2
    b.run()
    assert "ai_chat" not in b.session_state or b.session_state["ai_chat"] == []

    # a new case (clear profile) forgets the previous patient's conversation
    a.button(key="clear_profile").click().run()
    assert "ai_chat" not in a.session_state or a.session_state["ai_chat"] == []


def test_explain_alerts_and_language(monkeypatch, stand_in):
    _enable(monkeypatch, stand_in.url)
    at = _demo(AppTest.from_file(APP_PATH, default_timeout=60))
    at.button(key="ai_explain_alerts").click().run()
    assert not at.exception and len(stand_in.requests) == 1
    assert "Answer in English" in stand_in.requests[0]["messages"][0]["content"]
    at.button(key="toggle_lang").click().run()
    assert "Klinik uyarılar" in _md(at)
    assert "%" not in _md(at)
