# ARDDS · UI Inspection Checklist (M4-02)

Inspection of `app/streamlit_app.py` (v0.3.0) against formal interface and safety requirements R2, R4, R5, R7, and R8.

| Requirement | Check Item | Result | Evidence |
| --- | --- | --- | --- |
| **R2** | Physician can search English clinical terms/synonyms and add suggested HPO terms | **PASS** | `tests/test_app_input.py::test_input_add_change_status_and_remove_r2`; `evidence/screens/ui_input.png` |
| **R2** | Every added term can be marked `present`, `absent`, or `unknown` and removed before ranking | **PASS** | `tests/test_app_input.py` (100% editable); `evidence/screens/ui_input.png` |
| **R2** | Age, sex, and Argo Delphi 2025 red-flag checklist record input without blocking workflow | **PASS** | `tests/test_app_input.py`; sidebar in `evidence/screens/ui_input.png` |
| **R4** | 0 or 1 observed terms abstains with `"Insufficient phenotype evidence"` and shows 0 candidates | **PASS** | `tests/test_app_results.py::test_results_abstention_0_1_2_terms_and_r8_compliance`; `evidence/screens/ui_abstain.png` |
| **R4** | ≥2 observed terms displays at most 5 candidates numbered `#1`–`#5` | **PASS** | `tests/test_app_results.py`; `evidence/screens/ui_results.png` |
| **R5** | Each candidate displays collapsed-by-default details containing Matched (`exact`/`broader`), Conflicting, and Not recorded (≤10) lists, or explicit `"none"` | **PASS** | `tests/test_app_results.py`; `reports/r5_audit.json` (250/250 = 100%); `evidence/screens/ui_results.png` |
| **R7** | Associated genes show source (`HPO genes_to_disease.txt`), version (`v2026-09-01`), `"reference information only"` label, and fixed `"no verified test recommendation"` | **PASS** | `tests/test_genes.py` (0 unattributed); `tests/test_app_results.py`; `evidence/screens/ui_results.png` |
| **R8** | Top disclaimer `"Not a diagnosis · Research use only"` visible on every screen | **PASS** | `tests/test_app_results.py`; all 3 screenshots in `evidence/screens/` |
| **R8** | `"A disease not listed is not excluded."` visible on results and abstain views | **PASS** | `tests/test_app_results.py`; `evidence/screens/ui_abstain.png`, `ui_results.png` |
| **R8** | Zero `%` characters and zero occurrences of `"probability"` anywhere in UI output | **PASS** | `tests/test_app_results.py` asserts `"%" not in txt` and `"probability" not in txt.lower()` across 0/1/2-term states |
| **R8 / U1** | Footer displays pinned data versions and first 8 chars of SHA-256 hashes | **PASS** | `tests/test_app_results.py` (`sha256:`); `evidence/screens/ui_abstain.png` |
