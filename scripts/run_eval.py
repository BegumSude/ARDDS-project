#!/usr/bin/env python3
"""Run ARDDS evaluation on dev/test/all splits with test-split freeze guard (M2-02)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ardds.annotations import load_hpoa
from ardds.eval_metrics import evaluate, pessimistic_rank, summarize_ranks
from ardds.evalset import NEURO_GROUP_ID, Case, load_cases_cached
from ardds.ontology import load_ontology
from ardds.rank import load_config, rank_all, rank_c1

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DEFAULT_CONFIG = ROOT / "config" / "ranker.json"
DEFAULT_SHA_PATH = ROOT / "config" / "ranker.sha256"
DEFAULT_TEST_FINAL = ROOT / "reports" / "test_final.json"
CASES_DIR = ROOT.parent / "0.1.27"
SUBSETS = ("all", "disjoint", "overlapping", "neuro_disjoint")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_test_split_guard(
    config_path: Path,
    sha_path: Path = DEFAULT_SHA_PATH,
    test_final_path: Path = DEFAULT_TEST_FINAL,
) -> None:
    """Enforce §4 test-split guard: refuse if ranker.sha256 missing/mismatched or test_final.json exists."""
    if test_final_path.exists():
        raise RuntimeError(
            f"Refusing --split test: {test_final_path} already exists (test split may only run once)."
        )
    if not sha_path.exists():
        raise RuntimeError(
            f"Refusing --split test: {sha_path} does not exist (freeze config in M2-04 first)."
        )
    expected = sha_path.read_text(encoding="utf-8").strip().split()[0]
    actual = sha256_file(config_path)
    if actual != expected:
        raise RuntimeError(
            f"Refusing --split test: config SHA-256 mismatch (actual={actual}, expected={expected})."
        )


def filter_subset(cases: list[Case], subset: str) -> list[Case]:
    if subset == "all":
        return cases
    if subset == "disjoint":
        return [c for c in cases if c.leak == "disjoint"]
    if subset == "overlapping":
        return [c for c in cases if c.leak == "overlapping"]
    if subset == "neuro_disjoint":
        return [c for c in cases if c.leak == "disjoint" and c.group == NEURO_GROUP_ID]
    raise ValueError(f"Unknown subset: {subset}")


def report_metadata(config_path: Path) -> dict[str, Any]:
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "config_sha256": sha256_file(config_path),
        "data_versions": {
            fname: {
                "release": info.get("release"),
                "sha256": info.get("sha256"),
                "version_line": info.get("version_line"),
            }
            for fname, info in versions.get("files", {}).items()
        },
    }


def evaluate_all_subsets(
    cases: list[Case],
    ranker_fn,
) -> dict[str, dict[str, Any]]:
    """Run ranker_fn once per case and summarize all 4 subsets."""
    import time

    per_case: list[tuple[Case, int, float]] = []
    for c in cases:
        prof = c.to_profile()
        t0 = time.perf_counter()
        ranked = ranker_fn(prof)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        r = pessimistic_rank(ranked, c.disease)
        per_case.append((c, r, dt_ms))

    out: dict[str, dict[str, Any]] = {}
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
        out[sub] = summarize_ranks([x[1] for x in sel], [x[2] for x in sel])
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate ARDDS rankers on Phenopacket Store.")
    parser.add_argument("--split", choices=("dev", "test", "all"), required=True)
    parser.add_argument("--method", choices=("c1", "c2", "both"), default="c2")
    parser.add_argument(
        "--subset",
        choices=("all", "disjoint", "overlapping", "neuro_disjoint", "suite"),
        default="neuro_disjoint",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    if args.split == "test":
        check_test_split_guard(args.config)

    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    cfg = load_config(args.config)
    all_cases = load_cases_cached(CASES_DIR, onto, ann, DATA_DIR / "cache" / "cases.pkl")

    if args.split == "all":
        split_cases = all_cases
    else:
        split_data = json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))
        c2s = split_data["case_to_split"]
        split_cases = [c for c in all_cases if c2s.get(c.id) == args.split]

    methods = ("c1", "c2") if args.method == "both" else (args.method,)
    results: dict[str, Any] = {}

    for m in methods:
        fn = (
            (lambda p: rank_c1(p, ann, onto))
            if m == "c1"
            else (lambda p: rank_all(p, ann, onto, cfg))
        )
        if args.subset == "suite":
            results[m] = evaluate_all_subsets(split_cases, fn)
        else:
            sub_cases = filter_subset(split_cases, args.subset)
            results[m] = {args.subset: evaluate(sub_cases, fn)}

    payload: dict[str, Any] = {
        **report_metadata(args.config),
        "split": args.split,
        "method": args.method,
        "subset": args.subset,
        "config": cfg,
        "results": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    for m, sub_map in results.items():
        for sub, metrics in sub_map.items():
            ci = metrics["ci95_top5"]
            print(
                f"[{args.split}] {m.upper()} {sub:14s} n={metrics['n']:5d} "
                f"Top1={metrics['top1']*100:5.2f}% Top3={metrics['top3']*100:5.2f}% "
                f"Top5={metrics['top5']*100:5.2f}% (95%CI {ci[0]*100:.2f}-{ci[1]*100:.2f}%) "
                f"MRR={metrics['mrr']:.4f} p95={metrics['latency_ms']['p95']:.1f}ms"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
