# ARDDS · Demo Script (about 3 minutes, slide 9)

Before the talk: `./run.sh` → http://localhost:8501, assistant off (`ARDDS_AI_ENABLED` unset), interface language English. Every result below was re-checked with the frozen ranker on 2026-12-13. The example case comes from the development split, never the locked test split.

1. **Disclaimer (10 s).** Point at "Not a diagnosis · Research use only" and "A disease not listed is not excluded."
2. **Abstention (20 s).** Search `seizure`, add **Seizure**. With one present finding ARDDS shows "Insufficient phenotype evidence" (R4).
3. **Ties are disclosed (30 s).** Add **Microcephaly**. Five candidates appear with the note that up to 817 diseases share the same match level; order inside a level is by OMIM number and carries no meaning.
4. **More findings narrow it (30 s).** Add **Hypotonia** and **Cerebellar atrophy**, add **Hepatomegaly** and set it to **Absent**. The tie shrinks to 134; rank-change badges (↑, ↓, new) appear.
5. **Example case (60 s).** Clear the profile, press **Load example case** (Platyspondyly, Mild intellectual disability, Cherry red spot of the macula present; Splenomegaly absent). #1 is **GM1-gangliosidosis, type III (OMIM:230650)**. Read the one-line rationale, open the card: matched, conflicting (Splenomegaly, marked absent) and not-recorded findings, gene `GLB1` as reference information with source and version, "no verified test recommendation".
6. **Close (10 s).** "No percentages, no diagnosis; the clinician decides."

Fallback if the live app fails: slide 9 screenshots (`reports/final/fig/ui_input.png`, `ui_results.png`).
