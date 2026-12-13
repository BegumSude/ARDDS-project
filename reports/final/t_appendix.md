# ARDDS final report — Appendices

## Appendices

The appendices support the main text. Appendix A is the user manual, Appendix B the source code and repository structure, Appendix D the raw test data behind Section 7, and Appendix F a short work log. Appendices C (schematics and PCB layout) and E (datasheet extracts) do not apply, because ARDDS is a software-only product with no custom hardware.

### Appendix A — User manual

**Warning.** ARDDS is **not a diagnostic tool** ("Not a diagnosis · Research use only"). It shows no percentages or probabilities and recommends no tests. A disease that is not listed is not excluded. Everything is computed on your computer and no patient data are written to disk. In the default configuration the application sends nothing over the internet. Do not enter real patient data.

**A.1 Installation (once).** Requirements: a laptop with macOS, Linux or Windows, Python 3.10 or newer and an internet connection for the first set-up only. In a terminal, inside the project folder:

1. `python3 -m venv .venv` — create a virtual environment.
2. `.venv/bin/pip install -r requirements.txt` and `.venv/bin/pip install -e .` — install the libraries and the `ardds` package.
3. `.venv/bin/python scripts/setup_data.py` — download the three HPO files and check their SHA-256 digests. The script stops if a digest does not match.
4. Optional check: `.venv/bin/python -m pytest -q` should report `107 passed`.
5. Optional semantic search: `.venv/bin/pip install -r requirements-semantic.txt` and `.venv/bin/python scripts/setup_embeddings.py` (downloads the 419 MB BioLORD-2023 model and embeds all 44,994 term names once, about 2 minutes on an M1 Pro). Without this step the search works by word matching only.

**A.2 Starting and stopping.** Run `./run.sh` and open **http://localhost:8501** in a browser. Stop the application with `Ctrl + C` in the terminal. Closing the browser tab or reloading the page clears the patient profile.

**A.3 Screen layout.**

| Area | Content |
| --- | --- |
| Header | Title and language switch (Türkçe / English); the **AI assistant** button appears only if the optional assistant is enabled |
| Warning strip | Permanent notice: not a diagnosis, research use only, the clinical decision belongs to the physician |
| Left sidebar | Patient information (age, sex), quick start (**Load example case**, "How to use in 3 steps"), red-flag checklist |
| Left column | Panel 1 *Add clinical finding*; Panel 2 *Patient's findings* |
| Right column | Panel 3 *Candidate diseases*, updated after every change on the left |
| Footer | ARDDS version and the version and SHA-256 digest of each data file |

**A.4 Quickest trial: the example case (10 seconds).** Click **Load example case** in the sidebar. The profile is filled with *Platyspondyly*, *Mild intellectual disability* and *Cherry red spot of the macula* (present) and *Splenomegaly* (absent). The right panel shows **#1 GM1-gangliosidosis, type III (OMIM:230650)** with "3 matched · 1 conflicting · 10 not recorded" and its ranking rationale. Click the card title to see all evidence and the gene reference `GLB1`. The case is taken from the development split, not from the locked test split.

**A.5 Panel 1: add a clinical finding.** There are three ways:

1. *English search.* Type a finding (for example `seizure`, `hypotonia`, `microcephaly`) and press Enter. Up to 10 HPO suggestions appear; if a synonym matched, it is shown next to the term, and a term found only by meaning is marked "found by meaning". Click **Add**.
2. *Turkish search of common findings.* Type a Turkish word (for example `nöbet`, `hipotoni`); Turkish characters are optional (`nobet` works). Matches from a fixed list of 44 common findings appear first, with the English term below; other HPO suggestions are folded.
3. *Common findings list.* Open **Choose from common findings**, filter by typing and select; the finding is added immediately.

The search box clears after each addition. Age and sex are optional context; they are never used for ranking.

**A.6 Panel 2: the patient's findings.** The panel shows counters for present, absent and unknown findings and a **Clear profile** button. Each finding has its HPO name and identifier and three one-click status buttons:

- **Present:** observed in the patient; used for ranking.
- **Absent:** looked for and not found; shown as a conflict for candidates that usually have it.
- **Unknown:** not examined or uncertain; never counted as a conflict.

The **✕** button removes a finding. Tip: mark findings you checked and did not find as absent; this helps separate candidates.

**A.7 Panel 3: candidate diseases.**

- At least **two present findings** are needed. With fewer, the panel shows "Insufficient phenotype evidence" and how many more findings are needed.
- With two or more, all 8,465 OMIM diseases are ranked and **at most five** candidates are shown.
- **Shared match level.** With generic findings (for example only *seizure* and *microcephaly*) hundreds of diseases have exactly the same score. A yellow warning appears and each affected card is labelled "same level as N diseases". The order of the five shown candidates is then by OMIM number only and has no meaning; add more specific findings.
- **Rank changes** after an edit: `↑2` (moved up two places), `↓1` (moved down one), `new` (entered the top five).
- **Closed card:** counts of matched, conflicting and not-recorded findings; a one-sentence ranking rationale; a short preview of each list.
- **Open card:** matched findings (*exact* or *related* through a broader or narrower HPO term), conflicting findings ("you marked absent; the disease usually has it" or "the disease is recorded as not having this"), up to ten disease features not yet recorded with their reference frequency (0–1), and the associated genes with source and release, under the fixed note that there is no verified test recommendation.
- **What do the labels mean?** at the bottom of the list explains all labels.

**A.8 Red-flag checklist.** Six items adapted from the Argo Delphi 2025 consensus. Ticking items only records them; it never changes the ranking or blocks anything.

**A.9 A one-minute workflow.** (1) Add *seizure* and *microcephaly*: five candidates appear with the label "same level as 817 diseases". (2) Add *hypotonia* and *cerebellar atrophy* from the common findings: the tie shrinks and rank-change badges appear. (3) Add *hepatomegaly* and set it to **Absent**. (4) Read the first candidate's rationale, then open its card and check the matched, conflicting and not-recorded findings.

**A.10 Optional assistant (default off).** The ranking never uses a language model. An optional assistant can explain the on-screen result in plain language. To enable it, an operator sets `ARDDS_AI_ENABLED=1` and an API key in the local `.env` file (see `.env.example`) and restarts the application. The key stays in that file and is never shared or included in the submission package. The assistant cannot change the ranking, refuses diagnosis, test and treatment questions, removes unsupported citations and hides answers with percentages. It receives only HPO/OMIM identifiers, term names, the result list and the question. Never type real patient data. AI text can be wrong; the physician decides.

**A.11 Troubleshooting.**

| Problem | Solution |
| --- | --- |
| `./run.sh` reports missing data | Run `.venv/bin/python scripts/setup_data.py` (needs internet once) |
| Digest mismatch during set-up | Delete the partial download in `data/` and run the set-up again |
| Port 8501 already in use | Stop the other Streamlit process or run `.venv/bin/streamlit run app/streamlit_app.py --server.port 8502` |
| "Insufficient phenotype evidence" | Mark at least two findings as present |
| Many tied candidates | Add more specific findings, or mark examined findings as absent |
| Assistant shows "not connected" | Check `ARDDS_AI_ENABLED` and the key in `.env`; the rule-based alerts work without a key |

### Appendix B — Source code and repository

**Repository:** https://github.com/BegumSude/ARDDS-project (private; access is given to the instructor on request). The code runs with the commands in Appendix A.1. Folder structure:

| Folder or file | Content |
| --- | --- |
| `src/ardds/` | The engine: `ontology.py`, `annotations.py`, `search.py`, `semantic.py`, `profile.py`, `rank.py`, `explain.py`, `genes.py`, `common_findings.py`, `evalset.py`, `eval_metrics.py`; `assistant/` (optional assistant) |
| `app/` | Streamlit interface (`streamlit_app.py`), stylesheet (`styles.css`), assistant panel (`assistant_panel.py`) |
| `config/` | Frozen ranker configuration (`ranker.json`) and its SHA-256 digest (`ranker.sha256`) |
| `scripts/` | Data set-up, evaluation, ablation, locked test run, robustness, R1 and R5 measurement, latency, figures, number check, report and slide builders |
| `tests/` | 17 pytest files (107 tests) for every module and the interface |
| `data/` | Downloaded HPO files, `VERSIONS.json`, `split.json`, cache (created by the set-up script) |
| `reports/` | Result files of every test (Appendix D) and the final report sources |
| `docs/` | UI checklist, heuristic evaluation, usability protocol and cases |
| `quickstart/` | Run guide, Turkish user guide and glossary |
| `README.md`, `run.sh`, `requirements.txt`, `pyproject.toml` | Overview, start script, pinned dependencies, package definition |

The key functions are `search_terms()`, `rank()` and `explain()`; {tbl:modules} lists their signatures.

### Appendix D — Raw test data

All files are in `reports/` of the repository and were produced by the scripts named in Section 7.

| File | Content | Used in |
| --- | --- | --- |
| `eval_data_audit.json` | Corpus audit: evaluable and excluded cases, overlapping and disjoint counts | Section 6.4 |
| `a2_reproduction.json` | Reproduction of the Assignment 2 benchmark | {tbl:repro} |
| `split.json` (in `data/`) | PMID-grouped development and test split | Section 6.4 |
| `dev_baseline.json` | Development baseline before tuning | Section 6.4 |
| `ablation_dev.json`, `ablation_dev.md` | 16-condition development ablation | {tbl:ablation} |
| `test_final.json`, `test_final.md` | Single locked test run (C1 and C2) | {tbl:test} |
| `r3_robustness.json`, `r3_robustness.md` | R3 robustness and publication bootstrap | {tbl:robust} |
| `r1_gold.csv`, `r1_review.md`, `r1_result.json`, `r1_result_hybrid.json`, `r1_result_hybrid_biolord.json`, `search_latency_biolord.json` | R1 phrase set, review, lexical and hybrid results, search latency | T1 |
| `r5_audit.json`, `r5_audit_synthetic.json` | R5 output audit | T5 |
| `latency.json` | R6 timing over 1,000 queries | T6 |
| `verification.md` | R1–R9 verification matrix | {tbl:tests} |
| `usability_results_TEMPLATE.csv` | Recording template for the planned user study | Section 7.4 |

### Appendix F — Work log

The full log of decisions and changes is kept in `WORKLOG.md` and `WORKBOARD.md` in the project folder; the main entries are summarised below.

| Date | Milestone | Decisions |
| --- | --- | --- |
| Weeks 5–8 | Assignments 1 and 2 | Real need, SC1–SC5; data audit and leakage finding; R1–R9; C2 selected; risk register |
| 12 Dec 2026 | M0–M1 | Plan approved; data pinned; core engine with unit tests |
| 12 Dec 2026 | M2 | PMID split; ablation; configuration A01 approved and frozen; single locked test run |
| 12 Dec 2026 | M3–M4 | Interface; R1, R5, R6 measured; heuristic review; verification matrix; clean installation |
| 12 Dec 2026 | M5 drafts; revisions 4–5 | Report drafts; pre-submission review (normalization fix, tie disclosure, R3 verdict changed to FAIL); simpler interface |
| 13 Dec 2026 | Revision 6 and final | Teammate's interface redesign and optional assistant merged; figures recaptured; Word/PDF report; presentation |
