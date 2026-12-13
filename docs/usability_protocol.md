# ARDDS · Usability Study Protocol (Planned / Not Yet Executed)

> **Status:** Planned study protocol and measurement template. No human-subject usability testing was performed within the 2-day course project timeline; this is reported explicitly as a limitation in the final report.

## 1. Study Objective
Evaluate whether target clinicians (pediatricians, pediatric neurologists, clinical geneticists) or senior medical/biomedical trainees can enter clinical findings, confirm three-state HPO profiles, interpret explained differential candidates, and recognize ARDDS's non-diagnostic boundaries within a simulated 10–15 minute consultation.

## 2. Participants & Ethics Note
- **Planned sample:** 5–8 participants (medical students, residents, or clinicians) recruited voluntarily.
- **Ethics & privacy:** Uses only de-identified published Phenopacket Store vignettes (`docs/usability_cases.md`, `dev` split only). No real patient data is collected. Institutional ethics approval / exemption must be obtained prior to recruiting human participants; written informed consent is required before each session.

## 3. Session Procedure (~25 minutes per participant)
1. **Briefing (3 min):** Explain that ARDDS is a local research prototype (not a diagnostic device) and demonstrate one practice term.
2. **Three scripted scenarios (15 min):** Complete Scenarios 1 (Easy), 2 (Medium), and 3 (Hard) from `docs/usability_cases.md` while thinking aloud.
3. **Post-session questionnaire (5 min):** Complete the 10-item System Usability Scale (SUS) below and two open-ended debrief questions.

## 4. Quantitative Metrics (Logged in `reports/usability_results_TEMPLATE.csv`)
- Task completion rate (%) per scenario.
- Time on task (seconds) per scenario.
- Number of HPO search queries required per finding.
- Correct recognition of `"Not a diagnosis"` and `"no verified test recommendation"` (binary check).
- Composite SUS score (0–100; target ≥ 70).

## 5. System Usability Scale (SUS — 1 to 5 Likert: Strongly Disagree to Strongly Agree)
1. I think that I would like to use this system frequently.
2. I found the system unnecessarily complex.
3. I thought the system was easy to use.
4. I think that I would need the support of a technical person to be able to use this system.
5. I found the various functions in this system were well integrated.
6. I thought there was too much inconsistency in this system.
7. I would imagine that most people would learn to use this system very quickly.
8. I found the system very cumbersome to use.
9. I felt very confident using the system.
10. I needed to learn a lot of things before I could get going with this system.
