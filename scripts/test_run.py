#!/usr/bin/env python3
"""One-shot locked test-split evaluation (M2-05).

Refuses to run if config/ranker.sha256 is missing/mismatched or reports/test_final.json exists.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from ardds.annotations import load_hpoa
from ardds.eval_metrics import pessimistic_rank, summarize_ranks
from ardds.evalset import NEURO_GROUP_ID, Case, load_cases_cached
from ardds.ontology import load_ontology
from ardds.rank import load_config, rank_all, rank_c1
from run_eval import (
    CASES_DIR,
    DATA_DIR,
    DEFAULT_CONFIG,
    DEFAULT_SHA_PATH,
    DEFAULT_TEST_FINAL,
    SUBSETS,
    check_test_split_guard,
    report_metadata,
)

OUT_JSON = DEFAULT_TEST_FINAL
OUT_MD = ROOT / "reports" / "test_final.md"
MIN_GROUP_CASES = 30


def _run_method(cases: list[Case], ranker_fn, onto) -> dict[str, Any]:
    per_case: list[tuple[Case, int, float]] = []
    for c in cases:
        prof = c.to_profile()
        t0 = time.perf_counter()
        ranked = ranker_fn(prof)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        r = pessimistic_rank(ranked, c.disease)
        per_case.append((c, r, dt_ms))

    subsets: dict[str, dict[str, Any]] = {}
    for sub in SUBSETS:
        if sub == "all":
            sel = per_case
        elif sub == "disjoint":
            sel = [x for x in per_case if x[0].leak == "disjoint"]
        elif sub == "overlapping":
            sel = [x for x in per_case if x[0].leak == "overlapping"]
        else:
            sel = [
                x
                for x in per_case
                if x[0].leak == "disjoint" and x[0].group == NEURO_GROUP_ID
            ]
        subsets[sub] = summarize_ranks([x[1] for x in sel], [x[2] for x in sel])

    # Per-group breakdown (>= 30 cases) on test all and test disjoint
    by_group_all: dict[str, list[tuple[int, float]]] = defaultdict(list)
    by_group_disj: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for c, r, dt_ms in per_case:
        grp = c.group or "UNKNOWN"
        by_group_all[grp].append((r, dt_ms))
        if c.leak == "disjoint":
            by_group_disj[grp].append((r, dt_ms))

    def _summarize_groups(gmap: dict[str, list[tuple[int, float]]]) -> list[dict[str, Any]]:
        rows = []
        for grp, items in gmap.items():
            if len(items) < MIN_GROUP_CASES:
                continue
            name = onto.terms[grp]["name"] if grp in onto.terms else grp
            m = summarize_ranks([x[0] for x in items], [x[1] for x in items])
            rows.append({"group_id": grp, "group_name": name, **m})
        rows.sort(key=lambda r: (-r["n"], r["group_id"]))
        return rows

    return {
        "subsets": subsets,
        "groups_all_min30": _summarize_groups(by_group_all),
        "groups_disjoint_min30": _summarize_groups(by_group_disj),
    }


def main() -> int:
    # Enforce one-shot freeze guard BEFORE loading or scoring anything
    check_test_split_guard(
        DEFAULT_CONFIG, sha_path=DEFAULT_SHA_PATH, test_final_path=OUT_JSON
    )

    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    cfg = load_config(DEFAULT_CONFIG)
    all_cases = load_cases_cached(CASES_DIR, onto, ann, DATA_DIR / "cache" / "cases.pkl")
    split = json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))
    c2s = split["case_to_split"]
    test_cases = [c for c in all_cases if c2s.get(c.id) == "test"]

    c1_res = _run_method(test_cases, lambda p: rank_c1(p, ann, onto), onto)
    c2_res = _run_method(test_cases, lambda p: rank_all(p, ann, onto, cfg), onto)

    # R3 evaluation on locked test neuro_disjoint
    c2_nd = c2_res["subsets"]["neuro_disjoint"]
    c1_nd = c1_res["subsets"]["neuro_disjoint"]
    target_met = c2_nd["top5"] >= 0.20
    ci_disjoint_from_c1 = c2_nd["ci95_top5"][0] > c1_nd["ci95_top5"][1]
    r3_pass = target_met and ci_disjoint_from_c1

    # Also compute disjoint C2 vs C1 CI separation
    c2_d = c2_res["subsets"]["disjoint"]
    c1_d = c1_res["subsets"]["disjoint"]
    disjoint_ci_separated = c2_d["ci95_top5"][0] > c1_d["ci95_top5"][1]

    r3_verdict = {
        "primary_subset": "test neuro_disjoint",
        "n": c2_nd["n"],
        "c2_top5": c2_nd["top5"],
        "c2_ci95_top5": c2_nd["ci95_top5"],
        "c1_top5": c1_nd["top5"],
        "c1_ci95_top5": c1_nd["ci95_top5"],
        "target_top5_ge_20pct": target_met,
        "ci95_non_overlapping_with_c1": ci_disjoint_from_c1,
        "r3_full_pass": r3_pass,
        "test_disjoint_c2_top5": c2_d["top5"],
        "test_disjoint_c1_top5": c1_d["top5"],
        "test_disjoint_ci95_separated": disjoint_ci_separated,
    }

    report = {
        **report_metadata(DEFAULT_CONFIG),
        "split": "test",
        "n_test_cases": len(test_cases),
        "config": cfg,
        "r3_verdict": r3_verdict,
        "results": {
            "c1": c1_res,
            "c2": c2_res,
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Write human-readable Markdown report
    verdict_str = (
        "GEÇTİ (hedef ≥%20 sağlandı ve C1 %95 GA ile örtüşmüyor)"
        if r3_pass
        else (
            "KISMEN / HEDEF TUTMADI ("
            + ("hedef ≥%20 sağlandı" if target_met else "hedef ≥%20 sağlanamadı")
            + "; "
            + ("C1 %95 GA ile örtüşmüyor" if ci_disjoint_from_c1 else "C1 %95 GA ile örtüşüyor")
            + ")"
        )
    )

    lines = [
        "# ARDDS · Kilitli Test Bölmesi Final Sonuçları (M2-05)",
        "",
        f"- **Tarih (UTC):** {report['generated_at']}",
        f"- **Dondurulmuş ayar SHA-256:** `{report['config_sha256']}`",
        f"- **Ayar:** `use_frequency={cfg['use_frequency']}`, `freq_floor={cfg['freq_floor']}`, `absent_penalty={cfg['absent_penalty']}`, `normalize={cfg['normalize']}`",
        f"- **Test bölmesi:** n={len(test_cases)} vaka (tek seferlik kilitli koşu; sonuç ne olursa olsun ayar değiştirilmez)",
        "",
        "## R3 Kararı",
        "",
        f"- **Karar:** **{verdict_str}**",
        f"- **Test `neuro_disjoint` (n={c2_nd['n']}):**",
        f"  - **C2:** Top-5 = **{c2_nd['top5']*100:.2f}%** (95% GA: {c2_nd['ci95_top5'][0]*100:.2f}%–{c2_nd['ci95_top5'][1]*100:.2f}%), MRR = {c2_nd['mrr']:.4f}",
        f"  - **C1:** Top-5 = **{c1_nd['top5']*100:.2f}%** (95% GA: {c1_nd['ci95_top5'][0]*100:.2f}%–{c1_nd['ci95_top5'][1]*100:.2f}%), MRR = {c1_nd['mrr']:.4f}",
        f"- **Test `disjoint` (n={c2_d['n']}):** C2 Top-5 = **{c2_d['top5']*100:.2f}%** (95% GA: {c2_d['ci95_top5'][0]*100:.2f}%–{c2_d['ci95_top5'][1]*100:.2f}%) vs C1 **{c1_d['top5']*100:.2f}%** (95% GA: {c1_d['ci95_top5'][0]*100:.2f}%–{c1_d['ci95_top5'][1]*100:.2f}%)",
        "",
        "## Dört Alt Küme Özeti (Test Bölmesi)",
        "",
        "| Yöntem | Alt küme | n | Top-1 | Top-3 | Top-5 | Top-5 %95 GA | MRR | p50 (ms) | p95 (ms) |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |",
    ]
    for method_name, res in (("C1", c1_res), ("C2", c2_res)):
        for sub in SUBSETS:
            m = res["subsets"][sub]
            lines.append(
                f"| {method_name} | {sub} | {m['n']} | {m['top1']*100:.2f}% | {m['top3']*100:.2f}% | "
                f"{m['top5']*100:.2f}% | {m['ci95_top5'][0]*100:.2f}%–{m['ci95_top5'][1]*100:.2f}% | "
                f"{m['mrr']:.4f} | {m['latency_ms']['p50']:.1f} | {m['latency_ms']['p95']:.1f} |"
            )

    lines.extend(
        [
            "",
            f"## Grup Bazlı C2 Sonuçları — Test Disjoint (n ≥ {MIN_GROUP_CASES})",
            "",
            "| Grup ID | Organ Sistemi | n | Top-1 | Top-5 | Top-5 %95 GA | MRR |",
            "| --- | --- | ---: | ---: | ---: | --- | ---: |",
        ]
    )
    for row in c2_res["groups_disjoint_min30"]:
        lines.append(
            f"| {row['group_id']} | {row['group_name']} | {row['n']} | "
            f"{row['top1']*100:.2f}% | {row['top5']*100:.2f}% | "
            f"{row['ci95_top5'][0]*100:.2f}%–{row['ci95_top5'][1]*100:.2f}% | {row['mrr']:.4f} |"
        )

    lines.extend(
        [
            "",
            f"## Grup Bazlı C2 Sonuçları — Test Tümü (n ≥ {MIN_GROUP_CASES})",
            "",
            "| Grup ID | Organ Sistemi | n | Top-1 | Top-5 | Top-5 %95 GA | MRR |",
            "| --- | --- | ---: | ---: | ---: | --- | ---: |",
        ]
    )
    for row in c2_res["groups_all_min30"]:
        lines.append(
            f"| {row['group_id']} | {row['group_name']} | {row['n']} | "
            f"{row['top1']*100:.2f}% | {row['top5']*100:.2f}% | "
            f"{row['ci95_top5'][0]*100:.2f}%–{row['ci95_top5'][1]*100:.2f}% | {row['mrr']:.4f} |"
        )

    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(f"R3 verdict: {verdict_str}")
    for method_name, res in (("C1", c1_res), ("C2", c2_res)):
        for sub in SUBSETS:
            m = res["subsets"][sub]
            print(
                f"[test] {method_name} {sub:14s} n={m['n']:4d} "
                f"Top1={m['top1']*100:5.2f}% Top3={m['top3']*100:5.2f}% "
                f"Top5={m['top5']*100:5.2f}% (95%CI {m['ci95_top5'][0]*100:.2f}-{m['ci95_top5'][1]*100:.2f}%) "
                f"MRR={m['mrr']:.4f} p95={m['latency_ms']['p95']:.1f}ms"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
