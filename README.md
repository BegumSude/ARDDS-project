# ARDDS — AI-Assisted Rare Disease Decision Support

> **Disclaimer:** **Not a diagnosis · Research use only.** ARDDS is an academic course prototype for differential support. It does **not** diagnose, display probabilities or percentage scores, order or recommend diagnostic tests, or replace clinical judgment. **A disease not listed is not excluded.** No real patient data is used or written to disk.

## Purpose
ARDDS is a local Streamlit application that maps clinician-entered English clinical findings to Human Phenotype Ontology (HPO) terms, maintains a three-state patient phenotype profile (`present` / `absent` / `unknown`), and ranks all OMIM rare diseases using ancestor-propagated, Information Content (IC)-weighted matching (**C2**). It displays at most **5 candidates** (abstaining with `"Insufficient phenotype evidence"` when fewer than 2 observed terms are present), each accompanied by:
- **Matched findings** (`exact` or `broader` ancestor/descendant),
- **Conflicting findings** (`patient_absent` or `disease_negated`; `unknown` is never treated as conflicting),
- **Annotated findings not recorded** (up to 10, sorted by reference frequency),
- **Associated genes** (`reference information only`, with source and release version, and a fixed `"no verified test recommendation"` note).

## Setup (Local)
Run all commands from inside the `ARDDS/` directory:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .
```

## Download Pinned HPO Data
Downloads `hp.obo`, `phenotype.hpoa`, and `genes_to_disease.txt` from HPO release `v2026-09-01` into `data/` and records SHA-256 hashes and version headers in `data/VERSIONS.json` (idempotent on subsequent runs):

```bash
.venv/bin/python scripts/setup_data.py
```

## Optional: Semantic HPO Search (R1)
Adds meaning-based term search next to word matching. It runs locally (no network at runtime) with the biomedical embedding model `FremyCompany/BioLORD-2023` (419 MB) through sentence-transformers; `--backend nomic` uses the general-purpose `nomic-embed-text-v1.5` through llama.cpp instead. Without these steps, or with `ARDDS_EMBED_BACKEND=none`, the app uses word matching only. R1 Top-3: 58.0% lexical, 66.0% nomic, 73.0% BioLORD (target 85%).

```bash
.venv/bin/pip install -r requirements-semantic.txt
.venv/bin/python scripts/setup_embeddings.py   # downloads BioLORD-2023, embeds all HPO names once (~2 min on an M1 Pro)
```

## Run Tests
```bash
.venv/bin/python -m pytest -q
```

## Run the Application
```bash
./run.sh
# or directly:
.venv/bin/streamlit run app/streamlit_app.py
```
Open `http://localhost:8501` in your browser. All computation runs locally; the application makes zero external network requests at runtime.

## Evaluation Commands (Development / Research)
```bash
# Evaluate on dev split (example)
.venv/bin/python scripts/run_eval.py --split dev --method c2 --subset neuro_disjoint --out reports/dev_check.json

# 16-condition dev ablation study
.venv/bin/python scripts/ablation.py

# 1,000-query re-ranking latency benchmark (R6)
.venv/bin/python scripts/time_rerank.py

# R1 term search evaluation (lexical; add --mode hybrid for lexical + semantic, ARDDS_EMBED_BACKEND=biolord|nomic)
.venv/bin/python scripts/eval_r1.py
```
*(Note: `--split test` is locked by `config/ranker.sha256` and refuses to run if `reports/test_final.json` already exists.)*

## Directory Structure
```text
ARDDS/
├── src/ardds/       Core Python package (ontology, annotations, search, semantic, profile, rank, explain, genes, evalset, eval_metrics)
├── app/             Local Streamlit UI (streamlit_app.py)
├── scripts/         Data setup, evaluation, ablation, latency, R1/R5 audits
├── tests/           Unit tests and Streamlit AppTests (pytest)
├── config/          Frozen ranker configuration (ranker.json, ranker.sha256)
├── data/            Pinned HPO files, VERSIONS.json, split.json, cache/
├── reports/         JSON/Markdown evaluation & verification reports, final/
├── evidence/        UI screenshots (screens/)
├── docs/            UI checklist, Nielsen heuristic evaluation, usability protocol & scenarios
└── deliverables/    Final submission package
```

## License & Citations
- **Human Phenotype Ontology (HPO):** Gargano, M. A., et al. (2024). *The Human Phenotype Ontology in 2024: phenotypes around the world.* Nucleic Acids Research, 52(D1), D1333–D1346. Release `v2026-09-01` (`hp.obo`, `phenotype.hpoa`, `genes_to_disease.txt`), https://hpo.jax.org.
- **Phenopacket Store (BSD-3-Clause):** Danis, D., et al. (2025). *A corpus of GA4GH phenopackets: Case-level phenotyping for genomic diagnostics and discovery.* Human Genetics and Genomics Advances, 6(1), 100371. Release `0.1.27`, https://github.com/monarch-initiative/phenopacket-store.
- **Red-flag checklist reference:** Limongelli, G., et al. (2025). *Argo Delphi consensus statement on red flags and clinical gateways towards rare disease diagnosis.* Scientific Reports, 15, 39411.

## Optional AI Clinical Assistant (off by default)
ARDDS can show an assistant panel that explains the current result in plain language. It is an add-on: with `ARDDS_AI_ENABLED` unset, the app is unchanged and makes no external requests.

- **What it does:** rule-based clinical alerts (insufficient evidence, shared match level, conflicts, frequent features not yet recorded, unknown vs absent, red flags, multi-system combinations), an "Explain alerts with AI" summary, and a chat for questions about the current session.
- **What it does not do:** it never calls or changes the ranker. It reads a frozen snapshot of the `rank()`/`explain()` output already on screen. It does not diagnose, recommend tests or give treatment advice; such questions are refused locally without calling the model.
- **Grounding:** answers may use only the session and numbered sources retrieved from `hp.obo`, `phenotype.hpoa` (per-annotation reference and evidence code), the Phenopacket Store summary and the literature cited above. Citations or identifiers that were not retrieved are removed; percentages and probability wording are blocked (R8).
- **Privacy:** only HPO/OMIM identifiers, term names and engine output are sent. Age, sex and free text other than the question are not. Chat history stays in the browser session and is cleared with the profile.

```bash
cp .env.example .env        # then set ARDDS_AI_ENABLED=1 and ANTHROPIC_API_KEY (or the OpenAI settings)
./run.sh
```
Code: `src/ardds/assistant/` (services) and `app/assistant_panel.py` (UI). Tests: `tests/test_assistant.py`, `tests/test_assistant_app.py`.
