# ARDDS · Expert Heuristic Evaluation (Nielsen's 10 Heuristics)

- **Method:** Structured expert inspection of `app/streamlit_app.py` (v0.3.0) against Jakob Nielsen's 10 usability heuristics.
- **Severity scale:** `0` = not a usability problem; `1` = cosmetic; `2` = minor; `3` = major; `4` = usability catastrophe.
- **Limitation:** No clinician or human-participant usability testing was conducted in this project; participant testing is documented as a planned future study (`docs/usability_protocol.md`).

| # | Nielsen Heuristic | Finding in ARDDS v0.3.0 | Severity (0–4) | Remediation / Status |
| --- | --- | --- | :---: | --- |
| 1 | Visibility of system status | Live re-ranking indicators (`[↑N]`, `[↓N]`, `[new]`), abstain banner, and footer data versions/SHA-256 clearly communicate state. Adding a compact count summary of `present` / `absent` / `unknown` terms above the profile improves at-a-glance status. | 1 | **Applied (M4-02):** Added profile state counter caption in `app/streamlit_app.py`. |
| 2 | Match between system and real world | Physicians type everyday English findings, while HPO labels are sometimes technical. Lexical search achieves 57% exact Top-3 (73% including parent/child near hits) on paraphrased phrases (`reports/r1_result.json`). | 2 | **Documented limitation:** Synonym match text is shown inline; semantic/NLP search is out of scope (§3) and recommended for future work. |
| 3 | User control and freedom | Every term can be switched between `present`/`absent`/`unknown` or removed with one click. No single-click "Clear all findings" button existed for starting a new patient quickly. | 2 | **Applied (M4-02):** Added non-blocking `"Clear profile"` button in `app/streamlit_app.py`. |
| 4 | Consistency and standards | Consistent HPO ID formatting (`HP:xxxxxxx`), deterministic `#1`–`#5` numbering, no `%` or probability language, uniform expander layout. | 0 | No change needed. |
| 5 | Error prevention | Abstention below 2 observed terms prevents ranking on thin evidence; duplicate additions are disabled (`"Added"` button). | 0 | No change needed. |
| 6 | Recognition rather than recall | Up to 10 live HPO suggestions with matched synonym text and non-blocking Argo Delphi 2025 red-flag checklist support recognition over recall. | 1 | No change needed. |
| 7 | Flexibility and efficiency of use | Re-ranking p95 is 17.65 ms (`reports/latency.json`), supporting rapid iterative refinement during a 10–15 minute consultation. | 0 | No change needed. |
| 8 | Aesthetic and minimalist design | Candidate details are collapsed by default (`expanded=False`) and `not_recorded` is capped at 10 items to prevent cognitive overload and alarm fatigue. | 0 | No change needed. |
| 9 | Help users recognize, diagnose, and recover from errors | Empty search shows `"No matching HPO terms found."`; `<2` observed terms explains `"Insufficient phenotype evidence"`. | 1 | No change needed. |
| 10 | Help and documentation | Top disclaimer, `"A disease not listed is not excluded."`, `"reference information only"`, and `"no verified test recommendation"` are inline; `README.md` covers setup and usage. | 1 | Covered by inline labels and `README.md` (`M4-04`). |
