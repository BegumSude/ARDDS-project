#!/usr/bin/env python3
"""Measure re-ranking latency across 1,000 dev queries (M3-03 / R6)."""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ardds.annotations import load_hpoa
from ardds.evalset import load_cases_cached
from ardds.explain import explain
from ardds.genes import load_genes
from ardds.ontology import load_ontology
from ardds.profile import Profile
from ardds.rank import load_config, rank

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"
CASES_DIR = ROOT.parent / "0.1.27"
OUT_PATH = ROOT / "reports" / "latency.json"
N_QUERIES = 1000
TARGET_P95_MS = 2000.0


def main() -> int:
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    genes = load_genes(DATA_DIR / "genes_to_disease.txt", DATA_DIR / "VERSIONS.json")
    cfg = load_config(CFG_PATH)
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))

    all_cases = load_cases_cached(CASES_DIR, onto, ann, DATA_DIR / "cache" / "cases.pkl")
    split = json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))
    c2s = split["case_to_split"]

    # Select 1,000 dev cases with at least 3 observed terms
    dev_cases = [
        c for c in all_cases if c2s.get(c.id) == "dev" and len(c.observed) >= 3
    ][:N_QUERIES]
    assert len(dev_cases) == N_QUERIES, f"Expected {N_QUERIES} dev cases, got {len(dev_cases)}"

    # Warm up inverted index once
    warm = Profile(observed=dev_cases[0].observed[:2], onto=onto)
    rank(warm, ann, onto, cfg, k=5)

    times_ms: list[float] = []
    for c in dev_cases:
        # Initial profile with N-1 terms, then add 1 term and time full re-rank + explain + genes
        prof = Profile(observed=c.observed[:-1], excluded=c.excluded, onto=onto)
        new_term = c.observed[-1]

        t0 = time.perf_counter()
        prof.set_status(new_term, "present")
        res = rank(prof, ann, onto, cfg, k=5)
        for cand in res["candidates"]:
            explain(prof, cand["disease_id"], ann, onto)
            genes.for_disease(cand["disease_id"])
        times_ms.append((time.perf_counter() - t0) * 1000.0)

    arr = np.asarray(times_ms, dtype=float)
    p50 = float(np.percentile(arr, 50))
    p95 = float(np.percentile(arr, 95))
    p99 = float(np.percentile(arr, 99))
    mean_ms = float(np.mean(arr))
    max_ms = float(np.max(arr))

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "config_sha256": hashlib.sha256(CFG_PATH.read_bytes()).hexdigest(),
        "data_versions": {
            fname: {
                "release": info.get("release"),
                "sha256": info.get("sha256"),
                "version_line": info.get("version_line"),
            }
            for fname, info in versions.get("files", {}).items()
        },
        "n_queries": N_QUERIES,
        "scope": "add 1 term + rank(k=5) + explain(top 5) + genes.for_disease(top 5)",
        "p50_ms": round(p50, 3),
        "p95_ms": round(p95, 3),
        "p99_ms": round(p99, 3),
        "mean_ms": round(mean_ms, 3),
        "max_ms": round(max_ms, 3),
        "target_p95_ms": TARGET_P95_MS,
        "r6_pass": p95 < TARGET_P95_MS,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R6 rerank latency ({N_QUERIES} dev queries): "
        f"p50={p50:.2f}ms p95={p95:.2f}ms p99={p99:.2f}ms max={max_ms:.2f}ms "
        f"(target < {TARGET_P95_MS:.0f}ms -> {'PASS' if report['r6_pass'] else 'FAIL'})"
    )
    return 0 if report["r6_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
