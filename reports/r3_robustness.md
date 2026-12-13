# ARDDS · R3 Robustness Analysis (Revizyon 4)

- Generated (UTC): 2026-12-12T09:48:13.379945+00:00
- Frozen config SHA-256: `360d2c8544f769f4d58caf24b61370367fe3858a3d4624beeb5d9e3fc1aed246`
- The test split was **not** scored again. Test numbers are copied from `reports/test_final.json`.

## C2 Top-5 on nervous-system, publication-disjoint cases

| Set | n | PMIDs | Diseases | Top-5 | 95% CI (Wilson) | 95% CI (PMID cluster bootstrap) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Locked test (M2-05) | 101 | 39 | 24 | 28.71% | 20.80%–38.19% | not computed (test not re-scored) |
| Dev | 854 | 94 | 53 | 14.75% | 12.53%–17.29% | 8.81%–36.91% |
| Full corpus (A2 reproduction) | 955 | — | — | 16.23% | 14.03%–18.70% | — |

## Reading

- The locked test subset is small and clustered: 101 cases from 39 publications and 24 diseases; the 5 largest publications contribute 43.56% of the cases.
- On the larger dev subset (854 cases, 94 publications) and on the full corpus the same frozen method reaches 14.75% and 16.23%, below the 20% target. The test value 28.71% is therefore most likely an optimistic draw from a few publications, not the expected performance.
- Wilson intervals treat every case as independent. Treating the publication as the sampling unit widens the dev interval from 12.53%–17.29% to 8.81%–36.91%; the test interval would widen similarly.
- Score ties: on dev, pessimistic Top-5 is 14.75% and optimistic Top-5 is 25.18%. All reported metrics use the pessimistic value.

## R3 verdict

R3 requires Top-5 ≥ 20% **and** a 95% CI that does not overlap C1. On the locked test the CIs overlap (C2 20.80%–38.19% vs C1 9.99%–24.19%), and the dev and full-corpus estimates are below 20%. **R3 is not met (FAIL).** The point estimate on the locked test (≥20%) is reported but not used as evidence of success.
