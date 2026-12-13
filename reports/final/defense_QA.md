# ARDDS · Defense Questions and Answers

1. **Is there an LLM in the project?** The ranking uses no LLM: C2 is knowledge-based AI over the HPO ontology (information content, ancestor propagation), deterministic and explainable. An optional assistant (off by default) uses an LLM (Gemini in our setup) only to explain the on-screen result; it cannot change the ranking, must cite retrieved sources and refuses diagnosis, test and treatment questions. It was tested only with a stub model and is not part of R1–R9.
2. **Where is the "AI" then?** Knowledge representation and reasoning: the ontology hierarchy, IC weighting and ranking. We chose an interpretable method because clinicians must see why a disease is ranked.
3. **Why did R3 fail if C2 got 28.71% > 20%?** R3 also requires C2 to beat C1 with non-overlapping 95% CIs; they overlap (C2 20.80–38.19%, C1 9.99–24.19%). The subset is 101 cases from 39 papers; on larger sets the same frozen method gives 14.75% (dev) and 16.23% (full corpus).
4. **Why not tune until R3 passes?** The test split was scored once by design; re-tuning on it would turn it into training data. We report the failure.
5. **What is publication leakage?** 74.6% of Phenopacket cases come from papers HPO used to annotate the disease. Testing on them measures memorisation: Top-5 is 79.35% on overlapping vs. 43.95% on disjoint test cases.
6. **How did you split the data?** By PubMed ID (seed 42): 7,509 development and 2,836 locked test cases, zero shared papers.
7. **Why did the simplest configuration win?** In the 16-condition ablation, frequency weighting, absent penalties and normalisation all lowered dev recall; A01 (plain propagated IC) was best and was frozen by SHA-256.
8. **Why did R1 fail?** Word matching cannot link lay paraphrases with no shared words (Top-3 58.0%). We added local semantic search fused with word matching: a general model gave 66.0%, the biomedical model BioLORD-2023 73.0% Top-3 (Top-1 49.0%), still below 85%. Each model was scored once and nothing was fitted to the phrases. Top-1 is lower because HPO has many near-identical sibling terms (Hyperreflexia vs. Hyperactive patellar reflex); that is why R1 counts the top three and the user confirms the term. Next: fine-tuning on HPO synonyms and a fresh, clinician-validated phrase set.
9. **How do you handle ties?** Generic profiles tie many diseases (817 for seizure + microcephaly). The UI says so and that order within a tie is meaningless.
10. **Is it safe to use clinically?** No. It is a research prototype; clinical use would make it Software as a Medical Device (EU MDR Rule 11, Class IIa or higher) requiring clinical evaluation.
11. **How do you prevent automation bias?** No percentages or probabilities, persistent disclaimer, at most five candidates, explicit "not listed is not excluded", evidence lists per candidate.
12. **Why "unknown" separately from "absent"?** Missing information is not negative evidence; unknown terms never create conflicts.
13. **Privacy?** Runs locally, zero outbound requests by default, no patient data written to disk or logs. With the assistant on, only HPO/OMIM identifiers and the question are sent; no real patient data should be entered.
14. **How fast is it?** p95 re-ranking 17.65 ms over 1,000 queries (target < 2,000 ms).
15. **Why no usability study?** No clinicians within the schedule; we did a Nielsen heuristic review and prepared a protocol (3 vignettes, SUS target ≥ 70).
16. **How reproducible are the numbers?** Pinned HPO release v2026-09-01 with hashes, frozen ranker hash, 107 automated tests (also on a clean install), and `scripts/check_numbers.py` checks the report's numbers against the result files.
17. **Who did what?** See report Section 9, Table 10.
