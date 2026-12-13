#!/usr/bin/env python3
"""Evaluate HPO term search (R1) on reports/r1_gold.csv (M4-01 / M4-02).

    .venv/bin/python scripts/eval_r1.py                 # lexical search -> reports/r1_result.json
    .venv/bin/python scripts/eval_r1.py --mode hybrid   # lexical + local semantic search
                                                        # -> reports/r1_result_hybrid.json
"""

from __future__ import annotations

import argparse
import csv
import time
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ardds.ontology import load_ontology
from ardds.search import normalize_text, search_terms
from ardds.semantic import hybrid_search, load_semantic_index

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"
GOLD_PATH = ROOT / "reports" / "r1_gold.csv"
OUT_PATH = ROOT / "reports" / "r1_result.json"


def _build_all_hpo_strings(onto) -> set[str]:
    all_norm: set[str] = set()
    for info in onto.terms.values():
        if info["obsolete"]:
            continue
        if info["name"]:
            all_norm.add(normalize_text(info["name"]))
        for syn in info["synonyms"]:
            all_norm.add(normalize_text(syn))
    return all_norm


def _build_children_map(onto) -> dict[str, set[str]]:
    children: dict[str, set[str]] = defaultdict(set)
    for tid, info in onto.terms.items():
        if info["obsolete"]:
            continue
        for p in info["parents"]:
            children[p].add(tid)
    return children


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("lexical", "hybrid"), default="lexical")
    args = ap.parse_args()
    onto = load_ontology(DATA_DIR / "hp.obo")
    ap_backend = __import__("os").environ.get("ARDDS_EMBED_BACKEND", "nomic")
    out_path = (OUT_PATH if args.mode == "lexical" else OUT_PATH.with_name(
        "r1_result_hybrid.json" if ap_backend == "nomic" else f"r1_result_hybrid_{ap_backend}.json"))
    if args.mode == "hybrid":
        sem = load_semantic_index(onto, backend=ap_backend)
        if sem is None:
            print("semantic index unavailable: run scripts/setup_embeddings.py first")
            return 2
        search = lambda q: hybrid_search(onto, q, sem, k=10)  # noqa: E731
        search("warm up")
    else:
        search = lambda q: search_terms(onto, q, k=10)  # noqa: E731
    times_ms: list[float] = []
    all_hpo_norm = _build_all_hpo_strings(onto)
    children_map = _build_children_map(onto)

    rows: list[dict[str, str]] = []
    with GOLD_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    exact_copies: list[dict[str, str]] = []
    invalid_gold: list[dict[str, str]] = []
    top1_hits = 0
    top3_hits = 0
    near_hits = 0
    missed: list[dict[str, Any]] = []

    for i, row in enumerate(rows, start=1):
        phrase = row["phrase"].strip()
        gold_hpo = onto.canon(row["gold_hpo"].strip())
        norm_p = normalize_text(phrase)

        if norm_p in all_hpo_norm:
            exact_copies.append({"row": str(i), "phrase": phrase, "gold_hpo": gold_hpo})

        info = onto.terms.get(gold_hpo)
        if info is None or info["obsolete"]:
            invalid_gold.append({"row": str(i), "gold_hpo": gold_hpo})
            continue

        t0 = time.perf_counter()
        preds = search(phrase)
        times_ms.append((time.perf_counter() - t0) * 1000.0)
        top3_ids = [p["id"] for p in preds[:3]]

        is_top1 = bool(top3_ids and top3_ids[0] == gold_hpo)
        is_top3 = gold_hpo in top3_ids

        neighbors = set(info["parents"]) | children_map.get(gold_hpo, set())
        is_near = (not is_top3) and any(pid in neighbors for pid in top3_ids)

        if is_top1:
            top1_hits += 1
        if is_top3:
            top3_hits += 1
        elif is_near:
            near_hits += 1
        else:
            missed.append(
                {
                    "row": i,
                    "phrase": phrase,
                    "gold_hpo": gold_hpo,
                    "gold_name": info["name"],
                    "top3": [{"id": p["id"], "name": p["name"]} for p in preds[:3]],
                }
            )

    n = len(rows)
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))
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
        "mode": args.mode,
        "embedding_backend": ap_backend if args.mode == "hybrid" else None,
        "search_p95_ms": sorted(times_ms)[int(0.95 * (len(times_ms) - 1))] if times_ms else None,
        "n_phrases": n,
        "exact_copy_count": len(exact_copies),
        "exact_copies": exact_copies,
        "invalid_gold_count": len(invalid_gold),
        "top1_hits": top1_hits,
        "top3_hits": top3_hits,
        "near_hits": near_hits,
        "top1_acc": top1_hits / n if n else 0.0,
        "top3_acc": top3_hits / n if n else 0.0,
        "top3_or_near_acc": (top3_hits + near_hits) / n if n else 0.0,
        "r1_target": 0.85,
        "r1_pass": (len(exact_copies) == 0 and len(invalid_gold) == 0 and (top3_hits / n if n else 0.0) >= 0.85),
        "missed_count": len(missed),
        "missed": missed,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(
        f"R1 eval [{args.mode}] (n={n}): exact_copies={len(exact_copies)}, invalid_gold={len(invalid_gold)}, "
        f"Top-1={top1_hits}/{n} ({report['top1_acc']*100:.1f}%), "
        f"Top-3={top3_hits}/{n} ({report['top3_acc']*100:.1f}%), "
        f"Near={near_hits}/{n}, Top-3+Near={(top3_hits+near_hits)}/{n} ({report['top3_or_near_acc']*100:.1f}%)"
    )
    if exact_copies:
        print("EXACT COPIES FOUND:", exact_copies[:10])
    if invalid_gold:
        print("INVALID GOLD FOUND:", invalid_gold[:10])
    return 0 if len(exact_copies) == 0 and len(invalid_gold) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
