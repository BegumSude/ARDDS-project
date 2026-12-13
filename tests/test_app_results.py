from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py")


def _candidates(at: AppTest) -> list:
    return [e for e in at.expander if str(e.label).startswith("#")]


def _all_rendered_text(at: AppTest) -> str:
    chunks = []
    for attr in ("warning", "info", "markdown", "caption", "title", "header", "subheader", "text"):
        for el in getattr(at, attr, ()):
            val = getattr(el, "value", "")
            if val:
                chunks.append(str(val))
    for exp in getattr(at, "expander", ()):
        if getattr(exp, "label", None):
            chunks.append(str(exp.label))
    return "\n".join(chunks)


def test_results_abstention_0_1_2_terms_and_r8_compliance():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    # 0 observed terms -> abstain + disclaimer + no % / no "probability"
    txt0 = _all_rendered_text(at)
    assert "Not a diagnosis · Research use only" in txt0
    assert "Insufficient phenotype evidence" in txt0
    assert "A disease not listed is not excluded." in txt0
    assert "%" not in txt0
    assert "probability" not in txt0.lower()
    assert len(_candidates(at)) == 0

    # 1 observed term -> still abstain
    at.text_input(key="finding_query").set_value("seizure").run()
    at.button(key="add_HP:0001250").click().run()
    assert not at.exception
    txt1 = _all_rendered_text(at)
    assert "Not a diagnosis · Research use only" in txt1
    assert "Insufficient phenotype evidence" in txt1
    assert "%" not in txt1
    assert "probability" not in txt1.lower()
    assert len(_candidates(at)) == 0

    # 2 observed terms -> at most 5 candidates, collapsed expanders, R5 lists + R7 note, R8 compliant
    at.text_input(key="finding_query").set_value("microcephaly").run()
    at.button(key="add_HP:0000252").click().run()
    assert not at.exception
    txt2 = _all_rendered_text(at)
    assert "Not a diagnosis · Research use only" in txt2
    assert "Insufficient phenotype evidence" not in txt2
    assert "A disease not listed is not excluded." in txt2
    assert "no verified test recommendation" in txt2
    assert "Matched findings" in txt2
    assert "Conflicting findings" in txt2
    assert "Annotated findings not recorded" in txt2
    assert "reference information only" in txt2
    assert "sha256:" in txt2
    assert "%" not in txt2
    assert "probability" not in txt2.lower()
    assert 1 <= len(_candidates(at)) <= 5
    # Revizyon 4: generic 2-term profile -> large score tie must be disclosed
    assert "share the same match level" in txt2
    assert "shared level with" in txt2


def test_reranking_shows_rank_change_indicators():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    # Add 2 terms -> initial ranking
    at.text_input(key="finding_query").set_value("seizure").run()
    at.button(key="add_HP:0001250").click().run()
    at.text_input(key="finding_query").set_value("microcephaly").run()
    at.button(key="add_HP:0000252").click().run()
    assert not at.exception
    assert len(_candidates(at)) == 5

    # Add 3rd distinctive term (macrocephaly / scoliosis) -> triggers re-ranking with ↑, ↓, or [new]
    at.text_input(key="finding_query").set_value("scoliosis").run()
    at.button(key="add_HP:0002650").click().run()
    assert not at.exception
    labels = [exp.label for exp in _candidates(at)]
    assert any(("[new]" in lbl) or ("[↑" in lbl) or ("[↓" in lbl) for lbl in labels), labels

