#!/usr/bin/env python3
"""R3 robustness analysis (Revizyon 4).

Puts the locked R3 test result in context WITHOUT scoring the test split again:
  1. Cluster structure of every neuro_disjoint split (cases, PMIDs, diseases) — no scoring.
  2. Top-5 for the frozen config on DEV neuro_disjoint and on the FULL corpus (the full-corpus
     numbers are read from reports/a2_reproduction.json, the PLAN §3 sanity-check exception).
  3. PMID-cluster bootstrap 95% CI on DEV neuro_disjoint vs the Wilson CI, to show how much
     wider an interval becomes once cases from the same publication are not treated as independent.
  4. Tie effect on DEV neuro_disjoint: pessimistic vs optimistic Top-5.

Test-split numbers are copied from reports/test_final.json (the one-shot M2-05 run).
"""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from ardds.annotations import load_hpoa
from ardds.eval_metrics import pessimistic_rank, wilson_ci95
from ardds.evalset import NEURO_GROUP_ID, load_cases_cached
from ardds.ontology import load_ontology
from ardds.rank import load_config, rank_all

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
REPORTS = ROOT / "reports"
CASES_DIR = ROOT.parent / "0.1.27"
CFG_PATH = ROOT / "config" / "ranker.json"
OUT_JSON = REPORTS / "r3_robustness.json"
OUT_MD = REPORTS / "r3_robustness.md"
N_BOOT = 2000
SEED = 42


def optimistic_rank(ranked: list[tuple[str, float]], target: str) -> int:
    score = next((s for d, s in ranked if d == target), None)
    if score is None:
        return len(ranked) + 1
    return 1 + sum(1 for _, s in ranked if s > score)


def cluster_bootstrap_ci(hits_by_pmid: dict[str, list[int]], n_boot: int, seed: int) -> list[float]:
    rng = random.Random(seed)
    pmids = list(hits_by_pmid)
    vals = []
    for _ in range(n_boot):
        sample = [rng.choice(pmids) for _ in pmids]
        h = sum(sum(hits_by_pmid[p]) for p in sample)
        n = sum(len(hits_by_pmid[p]) for p in sample)
        vals.append(h / n if n else 0.0)
    vals.sort()
    return [vals[int(0.025 * n_boot)], vals[int(0.975 * n_boot) - 1]]


def structure(cases) -> dict:
    pm = Counter(c.pmid for c in cases)
    return {
        "n_cases": len(cases),
        "n_pmids": len(pm),
        "n_diseases": len({c.disease for c in cases}),
        "largest_pmids": pm.most_common(5),
        "share_top5_pmids": round(sum(v for _, v in pm.most_common(5)) / len(cases), 4) if cases else 0.0,
    }


def main() -> int:
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    cfg = load_config(CFG_PATH)
    cases = load_cases_cached(CASES_DIR, onto, ann, DATA_DIR / "cache" / "cases.pkl")
    case_to_split = json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))["case_to_split"]

    def neuro_disjoint(split: str):
        return [
            c for c in cases
            if c.leak == "disjoint" and c.group == NEURO_GROUP_ID and case_to_split.get(c.id) == split
        ]

    dev_nd, test_nd = neuro_disjoint("dev"), neuro_disjoint("test")

    # Score DEV only.
    hits_by_pmid: dict[str, list[int]] = defaultdict(list)
    pess_hits = opt_hits = 0
    for c in dev_nd:
        ranked = rank_all(c.to_profile(), ann, onto, cfg)
        hit = int(pessimistic_rank(ranked, c.disease) <= 5)
        pess_hits += hit
        opt_hits += int(optimistic_rank(ranked, c.disease) <= 5)
        hits_by_pmid[c.pmid].append(hit)
    n_dev = len(dev_nd)

    test_final = json.loads((REPORTS / "test_final.json").read_text(encoding="utf-8"))
    t = test_final["results"]["c2"]["subsets"]["neuro_disjoint"]
    t1 = test_final["results"]["c1"]["subsets"]["neuro_disjoint"]
    full = json.loads((REPORTS / "a2_reproduction.json").read_text(encoding="utf-8"))["results"]["c2"]["neuro_disjoint"]

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "config_sha256": hashlib.sha256(CFG_PATH.read_bytes()).hexdigest(),
        "data_versions": json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8")),
        "structure": {"dev_neuro_disjoint": structure(dev_nd), "test_neuro_disjoint": structure(test_nd)},
        "c2_top5_neuro_disjoint": {
            "test_locked": {"n": t["n"], "top5": t["top5"], "ci95_wilson": t["ci95_top5"]},
            "test_locked_c1": {"n": t1["n"], "top5": t1["top5"], "ci95_wilson": t1["ci95_top5"]},
            "dev": {
                "n": n_dev,
                "top5": pess_hits / n_dev,
                "ci95_wilson": wilson_ci95(pess_hits, n_dev),
                "ci95_pmid_cluster_bootstrap": cluster_bootstrap_ci(hits_by_pmid, N_BOOT, SEED),
            },
            "full_corpus": {"n": full["n"], "top5": full["top5"], "ci95_wilson": full["ci95_top5"]},
        },
        "tie_effect_dev": {"top5_pessimistic": pess_hits / n_dev, "top5_optimistic": opt_hits / n_dev},
        "bootstrap": {"n_boot": N_BOOT, "seed": SEED, "unit": "PMID"},
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    d, f = out["c2_top5_neuro_disjoint"]["dev"], out["c2_top5_neuro_disjoint"]["full_corpus"]
    sd, st = out["structure"]["dev_neuro_disjoint"], out["structure"]["test_neuro_disjoint"]
    pc = lambda x: f"{x * 100:.2f}%"
    ci = lambda c: f"{pc(c[0])}–{pc(c[1])}"
    lines = [
        "# ARDDS · R3 Robustness Analysis (Revizyon 4)",
        "",
        f"- Generated (UTC): {out['generated_at']}",
        f"- Frozen config SHA-256: `{out['config_sha256']}`",
        "- The test split was **not** scored again. Test numbers are copied from `reports/test_final.json`.",
        "",
        "## C2 Top-5 on nervous-system, publication-disjoint cases",
        "",
        "| Set | n | PMIDs | Diseases | Top-5 | 95% CI (Wilson) | 95% CI (PMID cluster bootstrap) |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- |",
        f"| Locked test (M2-05) | {t['n']} | {st['n_pmids']} | {st['n_diseases']} | {pc(t['top5'])} | {ci(t['ci95_top5'])} | not computed (test not re-scored) |",
        f"| Dev | {d['n']} | {sd['n_pmids']} | {sd['n_diseases']} | {pc(d['top5'])} | {ci(d['ci95_wilson'])} | {ci(d['ci95_pmid_cluster_bootstrap'])} |",
        f"| Full corpus (A2 reproduction) | {f['n']} | — | — | {pc(f['top5'])} | {ci(f['ci95_wilson'])} | — |",
        "",
        "## Reading",
        "",
        f"- The locked test subset is small and clustered: {st['n_cases']} cases from {st['n_pmids']} publications and "
        f"{st['n_diseases']} diseases; the 5 largest publications contribute {pc(st['share_top5_pmids'])} of the cases.",
        f"- On the larger dev subset ({sd['n_cases']} cases, {sd['n_pmids']} publications) and on the full corpus the same frozen "
        f"method reaches {pc(d['top5'])} and {pc(f['top5'])}, below the 20% target. The test value {pc(t['top5'])} is therefore "
        "most likely an optimistic draw from a few publications, not the expected performance.",
        "- Wilson intervals treat every case as independent. Treating the publication as the sampling unit widens the dev interval "
        f"from {ci(d['ci95_wilson'])} to {ci(d['ci95_pmid_cluster_bootstrap'])}; the test interval would widen similarly.",
        f"- Score ties: on dev, pessimistic Top-5 is {pc(out['tie_effect_dev']['top5_pessimistic'])} and optimistic Top-5 is "
        f"{pc(out['tie_effect_dev']['top5_optimistic'])}. All reported metrics use the pessimistic value.",
        "",
        "## R3 verdict",
        "",
        "R3 requires Top-5 ≥ 20% **and** a 95% CI that does not overlap C1. On the locked test the CIs overlap "
        f"(C2 {ci(t['ci95_top5'])} vs C1 {ci(t1['ci95_top5'])}), and the dev and full-corpus estimates are below 20%. "
        "**R3 is not met (FAIL).** The point estimate on the locked test (≥20%) is reported but not used as evidence of success.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(OUT_MD.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
