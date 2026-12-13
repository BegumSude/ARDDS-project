from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py")


def test_input_add_change_status_and_remove_r2():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    # Top disclaimer present
    assert any("Not a diagnosis" in w.value for w in at.warning)

    # Search for "seizure" and add HP:0001250
    at.text_input(key="finding_query").set_value("seizure").run()
    assert not at.exception
    at.button(key="add_HP:0001250").click().run()
    assert not at.exception
    assert "HP:0001250" in at.session_state["profile_terms"]
    assert at.session_state["profile_terms"]["HP:0001250"]["status"] == "present"

    # Change status: present -> absent -> unknown
    at.radio(key="status_HP:0001250").set_value("absent").run()
    assert not at.exception
    assert at.session_state["profile_terms"]["HP:0001250"]["status"] == "absent"

    at.radio(key="status_HP:0001250").set_value("unknown").run()
    assert not at.exception
    assert at.session_state["profile_terms"]["HP:0001250"]["status"] == "unknown"

    # Set age, sex, and toggle a red flag (must not block anything)
    at.text_input(key="patient_age").set_value("5 years").run()
    at.selectbox(key="patient_sex").select("Female").run()
    at.checkbox(key="rf_multisystem").check().run()
    assert not at.exception

    # Remove term
    at.button(key="remove_HP:0001250").click().run()
    assert not at.exception
    assert "HP:0001250" not in at.session_state["profile_terms"]


def test_language_toggle_en_tr_preserves_profile():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert at.session_state["ui_lang"] == "EN"

    # Add a term in EN
    at.text_input(key="finding_query").set_value("seizure").run()
    at.button(key="add_HP:0001250").click().run()
    assert "HP:0001250" in at.session_state["profile_terms"]

    # Switch to TR
    at.button(key="toggle_lang").click().run()
    assert not at.exception
    assert at.session_state["ui_lang"] == "TR"
    assert "HP:0001250" in at.session_state["profile_terms"]
    assert any("Tanı koymaz" in w.value for w in at.warning)
    # Zero % or probability/olasılık in TR mode too
    all_txt = "\n".join(
        str(getattr(el, "value", ""))
        for attr in ("warning", "info", "markdown", "caption", "title", "header", "subheader")
        for el in getattr(at, attr, ())
    )
    assert "%" not in all_txt
    assert "olasılık" not in all_txt.lower()
    assert "probability" not in all_txt.lower()

    # Switch back to EN
    at.button(key="toggle_lang").click().run()
    assert not at.exception
    assert at.session_state["ui_lang"] == "EN"
    assert any("Not a diagnosis" in w.value for w in at.warning)



def test_search_box_clears_after_add():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    at.text_input(key="finding_query").set_value("seizure").run()
    at.button(key="add_HP:0001250").click().run()
    assert not at.exception
    assert at.text_input(key="finding_query").value == ""


def test_turkish_common_finding_search_and_quick_pick():
    """Revizyon 5: Turkish labels of curated common findings are searchable (UI helper only)."""
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    at.text_input(key="finding_query").set_value("nöbet").run()
    assert not at.exception
    at.button(key="addc_HP:0001250").click().run()
    assert "HP:0001250" in at.session_state["profile_terms"]

    # accent-insensitive: "kas guc" -> "Kas güçsüzlüğü"
    at.text_input(key="finding_query").set_value("kas guc").run()
    at.button(key="addc_HP:0001324").click().run()
    assert "HP:0001324" in at.session_state["profile_terms"]

    at.selectbox(key="quick_pick").select("HP:0001252").run()
    assert not at.exception
    assert "HP:0001252" in at.session_state["profile_terms"]
    assert at.selectbox(key="quick_pick").value is None


def test_load_example_case():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    at.button(key="load_example").click().run()
    assert not at.exception
    terms = at.session_state["profile_terms"]
    assert {t: m["status"] for t, m in terms.items()} == {
        "HP:0000926": "present",
        "HP:0001256": "present",
        "HP:0010729": "present",
        "HP:0001744": "absent",
    }
    labels = [e.label for e in at.expander if e.label.startswith("#")]
    assert labels and "OMIM:230650" in labels[0]
