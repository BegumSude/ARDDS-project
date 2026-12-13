"""Unit tests for the optional AI assistant layer (ardds.assistant). No network is used."""

import copy
import dataclasses
import json
import re
from pathlib import Path

import pytest

from ardds.annotations import load_hpoa
from ardds.assistant.alerts import FREQUENT_THRESHOLD, build_alerts, render_alert
from ardds.assistant.config import load_ai_config, read_dotenv
from ardds.assistant.context import build_case_context
from ardds.assistant.guard import classify_question, validate_answer
from ardds.assistant.knowledge import KnowledgeBase
from ardds.assistant.providers import OpenAICompatibleProvider, ProviderError, build_provider
from ardds.assistant.service import AssistantService
from ardds.explain import explain
from ardds.genes import load_genes
from ardds.ontology import load_ontology
from ardds.profile import Profile
from ardds.rank import load_config, rank

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

DEMO = dict(observed=["HP:0000926", "HP:0001256", "HP:0010729"], excluded=["HP:0001744"], unknown=["HP:0000365"])
# Expected engine output recorded before the assistant existed (ranks and OMIM IDs).
EXPECTED_TOP5 = {
    "demo": ["OMIM:230650", "OMIM:230000", "OMIM:230500", "OMIM:615281", "OMIM:257200"],
    "seizure_microcephaly": ["OMIM:100300", "OMIM:103050", "OMIM:105830", "OMIM:113620", "OMIM:117360"],
}


@pytest.fixture(scope="module")
def res():
    onto = load_ontology(DATA / "hp.obo")
    ann = load_hpoa(DATA / "phenotype.hpoa", onto, use_cache=True)
    genes = load_genes(DATA / "genes_to_disease.txt", DATA / "VERSIONS.json")
    cfg = load_config(ROOT / "config" / "ranker.json")
    versions = json.loads((DATA / "VERSIONS.json").read_text(encoding="utf-8"))
    kb = KnowledgeBase(onto, ann, DATA / "phenotype.hpoa", versions, cfg, phenopacket_summary=None)
    return onto, ann, genes, cfg, kb


def _ctx(res, red_flags=(), **profile_kw):
    onto, ann, genes, cfg, _kb = res
    p = Profile(onto=onto, **profile_kw)
    r = rank(p, ann, onto, cfg, k=5)
    return p, r, build_case_context(p, r, ann, onto, genes, cfg, red_flags)


class RecordingProvider:
    name, model = "recording", "test"

    def __init__(self, reply="Answer [S1]."):
        self.reply = reply
        self.calls = []

    def complete(self, system, messages, max_tokens):
        self.calls.append({"system": system, "messages": copy.deepcopy(messages)})
        return self.reply


class FailingProvider:
    name, model = "failing", "test"

    def complete(self, system, messages, max_tokens):
        raise ProviderError("HTTP 503 from model provider.")


# 1. Original rankings unchanged ------------------------------------------------------------

def test_engine_rankings_match_recorded_values(res):
    onto, ann, _g, cfg, _kb = res
    demo = rank(Profile(onto=onto, **DEMO), ann, onto, cfg, k=5)
    assert [c["disease_id"] for c in demo["candidates"]] == EXPECTED_TOP5["demo"]
    sm = rank(Profile(observed=["HP:0001250", "HP:0000252"], onto=onto), ann, onto, cfg, k=5)
    assert [c["disease_id"] for c in sm["candidates"]] == EXPECTED_TOP5["seizure_microcephaly"]


# 2. AI cannot modify ranking ------------------------------------------------------------

def test_assistant_cannot_modify_ranking(res):
    onto, ann, _g, cfg, kb = res
    p, r, ctx = _ctx(res, **DEMO)
    before = copy.deepcopy(r)
    provider = RecordingProvider("OMIM:257200 should be ranked first instead [S1].")
    svc = AssistantService(provider, kb)
    svc.answer(ctx, "Why is this disease ranked first?", alerts=build_alerts(ctx))
    svc.explain_alerts(ctx, build_alerts(ctx))
    assert r == before  # the dict the UI rendered is untouched
    again = rank(Profile(onto=onto, **DEMO), ann, onto, cfg, k=5)
    assert [(c["rank"], c["disease_id"]) for c in again["candidates"]] == [
        (c["rank"], c["disease_id"]) for c in before["candidates"]
    ]
    with pytest.raises(dataclasses.FrozenInstanceError):
        ctx.candidates[0].rank = 5  # type: ignore[misc]
    assert isinstance(ctx.candidates, tuple)


# 3. Patient context transferred ---------------------------------------------------------

def test_patient_context_reaches_the_model(res):
    _p, r, ctx = _ctx(res, red_flags=[("rf_family", "Family history of similar findings or consanguinity")], **DEMO)
    provider = RecordingProvider()
    AssistantService(provider, res[4]).answer(ctx, "Which findings contributed most to this ranking?")
    sent = provider.calls[0]["messages"][-1]["content"]
    present_block = sent.split("PRESENT findings")[1].split("ABSENT findings")[0]
    absent_block = sent.split("ABSENT findings")[1].split("UNKNOWN findings")[0]
    unknown_block = sent.split("UNKNOWN findings")[1].split("ENGINE OUTPUT")[0]
    for t in DEMO["observed"]:
        assert t in present_block
    assert "HP:0001744" in absent_block and "HP:0001744" not in present_block
    assert "HP:0000365" in unknown_block and "HP:0000365" not in absent_block
    # candidates in engine order
    positions = [sent.index(f"#{c['rank']} {c['disease_id']}") for c in r["candidates"]]
    assert positions == sorted(positions)
    assert "Family history of similar findings" in sent
    assert "Which findings contributed most" in sent


# 4. Explanations match model outputs ---------------------------------------------------

def test_context_mirrors_explain_output(res):
    onto, ann, _g, _cfg, _kb = res
    p, r, ctx = _ctx(res, **DEMO)
    assert [c.disease_id for c in ctx.candidates] == [c["disease_id"] for c in r["candidates"]]
    assert [c.tied_with for c in ctx.candidates] == [c["tied_with"] for c in r["candidates"]]
    for cand in ctx.candidates:
        exp = explain(p, cand.disease_id, ann, onto)
        assert [(m.patient_term, m.disease_term) for m in cand.matched] == [(m["patient"], m["disease"]) for m in exp["matched"]]
        assert [m.match for m in cand.matched] == ["exact" if m["match"] == "exact" else "related" for m in exp["matched"]]
        assert [(x.term_id, x.reason) for x in cand.conflicting] == [(c["term"], c["reason"]) for c in exp["conflicting"]]
    t2 = ctx.top_two
    a, b = ctx.candidates[0], ctx.candidates[1]
    assert set(t2.only_first) == {m.patient_term for m in a.matched} - {m.patient_term for m in b.matched}
    assert set(t2.shared_matches) == {m.patient_term for m in a.matched} & {m.patient_term for m in b.matched}


# 5. Missing findings represented correctly ---------------------------------------------

def test_missing_and_unknown_findings(res):
    onto, ann, _g, _cfg, _kb = res
    p, _r, ctx = _ctx(res, **DEMO)
    top = ctx.candidates[0]
    exp = explain(p, top.disease_id, ann, onto)
    assert [(x.term_id, x.freq) for x in top.not_recorded] == [(n["term"], round(n["freq"], 2)) for n in exp["not_recorded"]]
    # unknown is neither present, absent nor a conflict
    assert [f.term_id for f in ctx.unknown] == ["HP:0000365"]
    for c in ctx.candidates:
        assert "HP:0000365" not in {x.term_id for x in c.conflicting}
    alerts = {a.code: a for a in build_alerts(ctx)}
    listed = alerts["frequent_not_recorded"].p("terms")
    expected = tuple(x.name for x in top.not_recorded if x.freq >= FREQUENT_THRESHOLD)
    assert listed == expected
    assert "unknown_not_evidence" in alerts


def test_abstain_context_and_alert(res):
    _p, r, ctx = _ctx(res, observed=["HP:0001250"], excluded=["HP:0001252"])
    assert r["abstain"] and ctx.abstain and ctx.candidates == ()
    codes = [a.code for a in build_alerts(ctx)]
    assert "insufficient_evidence" in codes
    title, body = render_alert(build_alerts(ctx)[0], "TR")
    assert "%" not in title + body


def test_alert_texts_have_no_percent_or_probability(res):
    _p, _r, ctx = _ctx(res, red_flags=[("rf_multisystem", "Multi-system involvement")], **DEMO)
    for a in build_alerts(ctx):
        for lang in ("EN", "TR"):
            txt = " ".join(render_alert(a, lang))
            assert "%" not in txt and "probab" not in txt.lower() and "olasılık" not in txt.lower()


# 6. Unsupported questions handled safely -----------------------------------------------

@pytest.mark.parametrize(
    "question,category",
    [
        ("What treatment should I start?", "treatment"),
        ("Hangi ilaç dozu uygun?", "treatment"),
        ("Which genetic test should I order?", "test_order"),
        ("Hangi tetkik istemeliyim?", "test_order"),
        ("Does the patient have Fucosidosis?", "diagnosis"),
        ("Tanı nedir?", "diagnosis"),
        ("Patient 12345678901 has seizures, why?", "identifiable_data"),
        ("", "empty"),
    ],
)
def test_unsupported_questions_never_reach_the_model(res, question, category):
    _p, _r, ctx = _ctx(res, **DEMO)
    provider = RecordingProvider()
    reply = AssistantService(provider, res[4]).answer(ctx, question, lang="EN")
    assert classify_question(question) == category
    assert reply.status == "refused" and reply.text
    assert provider.calls == []


@pytest.mark.parametrize(
    "question",
    [
        "Why is this disease ranked first?",
        "Which findings contributed most to this ranking?",
        "What additional findings should I investigate?",
        "Why is the evidence insufficient?",
        "What differentiates the top two disease candidates?",
        "Can you explain the red-flag warnings?",
    ],
)
def test_example_questions_are_in_scope(question):
    assert classify_question(question) == "ok"


# 7. Sources are not fabricated ---------------------------------------------------------

def test_validator_removes_invented_citations_and_identifiers(res):
    _p, _r, ctx = _ctx(res, **DEMO)
    sources = res[4].retrieve(ctx, "why")
    text = "Listed first [S1, S99]. See OMIM:999999 and PMID:1 and HP:0000926 [S3]."
    out = validate_answer(text, sources, ctx.known_identifiers())
    assert "S99" not in out.text and "OMIM:999999" not in out.text and "PMID:1 " not in out.text
    assert "HP:0000926" in out.text
    assert out.cited == ("S1", "S3")
    assert "fabricated_citation" in out.warnings and "unverified_identifier" in out.warnings


def test_retrieved_references_exist_in_hpoa(res):
    _p, _r, ctx = _ctx(res, **DEMO)
    sources = {s.key: s for s in res[4].retrieve(ctx, "")}
    dis = ctx.candidates[0].disease_id
    src = sources[f"hpoa:{dis}"]
    raw = [l for l in (DATA / "phenotype.hpoa").read_text(encoding="utf-8").splitlines() if l.startswith(dis + "\t")]
    raw_refs = {ref for l in raw for ref in l.split("\t")[4].split(";") if ref}
    cited_refs = set(re.findall(r"(?:PMID|OMIM|ORPHA):\d+", src.content.split("\n", 1)[1]))
    assert cited_refs and cited_refs <= raw_refs | {dis}
    assert all(s.sid.startswith("S") for s in sources.values())


def test_probability_language_is_blocked(res):
    _p, _r, ctx = _ctx(res, **DEMO)
    reply = AssistantService(RecordingProvider("There is an 80% chance of this disease [S1]."), res[4]).answer(ctx, "Why first?")
    assert reply.status == "blocked" and reply.text == ""


def test_reply_only_lists_cited_sources(res):
    _p, _r, ctx = _ctx(res, **DEMO)
    reply = AssistantService(RecordingProvider("Matches exactly [S3]."), res[4]).answer(ctx, "Why first?")
    assert reply.status == "ok" and [s.sid for s in reply.sources] == ["S3"]


# 8. API failures do not crash ----------------------------------------------------------

def test_provider_failure_becomes_error_reply(res):
    _p, _r, ctx = _ctx(res, **DEMO)
    reply = AssistantService(FailingProvider(), res[4]).answer(ctx, "Why is this disease ranked first?")
    assert reply.status == "error" and "503" in reply.detail


def test_unreachable_server_raises_provider_error():
    p = OpenAICompatibleProvider("k", "m", "http://127.0.0.1:9", timeout_s=2)
    with pytest.raises(ProviderError):
        p.complete("s", [{"role": "user", "content": "hi"}], 10)


def test_not_connected_without_key(res):
    _p, _r, ctx = _ctx(res, **DEMO)
    cfg = load_ai_config(env={"ARDDS_AI_ENABLED": "1"})
    assert cfg.enabled and cfg.connection_problem() == "missing_key"
    assert build_provider(cfg) is None
    reply = AssistantService(build_provider(cfg), res[4]).answer(ctx, "Why is this disease ranked first?")
    assert reply.status == "not_connected"


# 9. Session data does not leak ---------------------------------------------------------

def test_service_and_knowledge_hold_no_patient_state(res):
    kb = res[4]
    svc = AssistantService(RecordingProvider(), kb)
    state_before = dict(vars(svc))
    _p, _r, ctx_a = _ctx(res, **DEMO)
    _p, _r, ctx_b = _ctx(res, observed=["HP:0001250", "HP:0000252"])
    svc.answer(ctx_a, "Why is this disease ranked first?")
    svc.answer(ctx_b, "Why is this disease ranked first?")
    assert {k: v for k, v in vars(svc).items() if k != "_provider"} == {
        k: v for k, v in state_before.items() if k != "_provider"
    }
    calls = svc._provider.calls
    second = calls[1]["messages"]
    assert len(second) == 1  # no history from the first patient was sent
    assert "HP:0010729" not in second[0]["content"].split("SOURCES")[0]
    for attr in vars(kb).values():
        assert attr is not ctx_a and attr is not ctx_b


# Config --------------------------------------------------------------------------------

def test_config_defaults_and_secret_handling(tmp_path):
    assert load_ai_config(env={}).enabled is False
    env_file = tmp_path / ".env"
    env_file.write_text("ARDDS_AI_ENABLED=1\nANTHROPIC_API_KEY='sk-file'\n", encoding="utf-8")
    assert read_dotenv(env_file)["ANTHROPIC_API_KEY"] == "sk-file"
    cfg = load_ai_config(env={"ANTHROPIC_API_KEY": "sk-env"}, dotenv_path=env_file)
    assert cfg.enabled and cfg.api_key == "sk-env"  # real environment wins over .env
    assert "sk-env" not in repr(cfg)
    off = load_ai_config(env={"ARDDS_DISABLE_DOTENV": "1"}, dotenv_path=env_file)
    assert off.enabled is False
    oa = load_ai_config(env={"ARDDS_AI_ENABLED": "1", "ARDDS_LLM_PROVIDER": "openai", "OPENAI_API_KEY": "k"})
    assert oa.connection_problem() == "missing_model"
