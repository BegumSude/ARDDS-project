# ARDDS · Usability Evaluation Scenarios

All three scenarios are adapted from the **development (`dev`) split** of the publication-disjoint nervous-system subset (`neuro_disjoint`). None of these cases or PMIDs appear in the locked test split (verified by `scripts/check_cases.py`).

## Scenario 1 (Easy) · Case ID: `PMID_21696388_V_5` (`PMID:21696388`)

**Patient vignette (plain text for participant):**
A young adult presents with progressive cognitive decline (dementia) accompanied by spasticity, brisk deep tendon reflexes (hyperreflexia), and an extensor plantar response (Babinski sign). On ocular examination, the patient has slow saccadic eye movements and vertical/supranuclear gaze palsy. On examination, tremor, rigidity, and bradykinesia are explicitly **absent**.

**Task:** Enter the observed and explicitly absent findings into ARDDS, review the candidate list, and inspect the explanation panel for the top candidate.

---

## Scenario 2 (Medium) · Case ID: `PMID_28652255_V_4` (`PMID:28652255`)

**Patient vignette (plain text for participant):**
A child presents with progressive ataxia, slurred speech (dysarthria), involuntary writhing movements (athetosis), supranuclear gaze palsy, and diminished deep tendon reflexes (hyporeflexia). Blood work shows low serum albumin (hypoalbuminemia), whereas hypercholesterolemia is explicitly **absent**.

**Task:** Enter the observed and absent findings, check the red-flag checklist as appropriate, and review the top-5 candidates and their conflicting/not-recorded findings.

---

## Scenario 3 (Hard) · Case ID: `PMID_28652255_V_3` (`PMID:28652255`)

**Patient vignette (plain text for participant):**
A child presents with ataxia, dysarthria, athetosis, supranuclear gaze palsy, and hyporeflexia. Laboratory testing explicitly rules out both hypoalbuminemia and hypercholesterolemia (**absent**).

**Task:** Enter the profile, inspect the candidate list and the "A disease not listed is not excluded" notice, and demonstrate adding a new finding to observe live re-ranking indicators (`↑`, `↓`, `new`).

---

## Appendix · Ground-Truth Diagnoses (Facilitator Only)

| Scenario | Case ID | PMID | Split | Leak | Ground-Truth OMIM Disease | C2 Rank |
| --- | --- | --- | --- | --- | --- | ---: |
| 1 (Easy) | `PMID_21696388_V_5` | `PMID:21696388` | `dev` | `disjoint` | `OMIM:606693` — Kufor-Rakeb syndrome | 1 |
| 2 (Medium) | `PMID_28652255_V_4` | `PMID:28652255` | `dev` | `disjoint` | `OMIM:208920` — Ataxia, early-onset, with oculomotor apraxia and hypoalbuminemia | 3 |
| 3 (Hard) | `PMID_28652255_V_3` | `PMID:28652255` | `dev` | `disjoint` | `OMIM:208920` — Ataxia, early-onset, with oculomotor apraxia and hypoalbuminemia | 47 |
