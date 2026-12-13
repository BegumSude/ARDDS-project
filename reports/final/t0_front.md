# Front matter (after the cover page, which scripts/build_report.py builds)

<!-- PAGEBREAK -->

#### Declaration of Originality

We, the undersigned, declare that this report and the product it describes are our own work. All material taken from other sources, including figures, code and text, has been acknowledged and referenced. Any use of software tools, including AI tools, is described in Section 10.4.

| Name | Student ID | Signature | Date |
| --- | --- | --- | --- |
| Osman Buğra Örten | 220504012 |   |   |
| Nisa Bozkurt | 220504014 |   |   |
| Melisa Abdelrahman | 220502004 |   |   |
| Begüm Sude Bölükbaş | 220504042 |   |   |
| Berra Günnur Bora | 230505004 |   |   |

#### Abstract

European patients with a rare genetic disease wait on average 4.7 years for a diagnosis, largely because multi-system phenotype patterns are not recognised during short consultations. ARDDS is a software-only, local decision-support prototype for paediatricians, paediatric neurologists and clinical geneticists. It maps typed English findings to Human Phenotype Ontology (HPO) terms, records each finding as present, absent or unknown, and ranks 8,465 OMIM diseases by ancestor-propagated, information-content-weighted matching (concept C2). It shows at most five candidates, each with matched, conflicting and unrecorded findings and attributed genes, and never a probability, a diagnosis or a test order. It was built in Python with a Streamlit interface on pinned HPO release v2026-09-01 and is covered by 107 automated tests. Nine requirements were verified on 10,345 GA4GH Phenopacket Store cases with a publication-disjoint split, a 16-condition development ablation and a single locked test run. Seven passed: re-ranking took 17.65 ms at the 95th percentile (target below 2,000 ms) and every displayed candidate carried all three evidence lists. Two failed: HPO search placed the correct term in the top three for 73.0% of 100 phrases with local biomedical semantic search (58.0% without; target 85%), and nervous-system Top-5 recall was 28.71% on 101 test cases, with a confidence interval overlapping the Jaccard baseline (15.84%), and 14.75% on 854 development cases. On all 405 disjoint test cases C2 nearly doubled the baseline (43.95% vs. 23.21%). ARDDS meets its safety, transparency and speed requirements; better term search and a stronger ranker are needed before any clinical study.

**Keywords:** rare disease; Human Phenotype Ontology; clinical decision support; semantic similarity; information content; explainable ranking

<!-- PAGEBREAK -->

<!-- TOC -->

#### List of Abbreviations

| Abbreviation | Meaning |
| --- | --- |
| A1, A2 | Assignment 1 (project proposal), Assignment 2 (analysis and concept selection) |
| AppTest | Streamlit's automated user-interface test framework |
| BME | Biomedical engineering (here: Molecular Biology and Genetics) |
| C1, C2, C3 | Concepts: exact-term Jaccard baseline, IC-weighted ontology matching (selected), hybrid with NLP/LLM |
| CDS | Clinical decision support |
| CE | Computer engineering (here: Software Engineering) |
| CI | Confidence interval |
| GA4GH | Global Alliance for Genomics and Health |
| HPO | Human Phenotype Ontology |
| HPOA | HPO annotation file (`phenotype.hpoa`) |
| IC | Information content |
| IE | Industrial engineering |
| KVKK | Turkish Personal Data Protection Law No. 6698 |
| LLM | Large language model |
| MDR | EU Medical Device Regulation 2017/745 |
| MRR | Mean reciprocal rank |
| NLP | Natural language processing |
| OMIM | Online Mendelian Inheritance in Man (disease identifiers) |
| PMID | PubMed identifier of a publication |
| R1–R9 | Formal requirements (Section 2) |
| RK1–RK14 | Risk register entries (Section 10.3) |
| SaMD | Software as a medical device |
| SC1–SC5 | Success criteria from Assignment 1 |
| SHA-256 | Secure Hash Algorithm (256-bit), used to pin data and configuration files |
| SUS | System Usability Scale |
| T1–T9 | Verification tests (Section 7) |
| UI | User interface |
