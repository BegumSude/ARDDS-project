"""Evaluation metrics with pessimistic tie-breaking and Wilson 95% CI (U9)."""

from __future__ import annotations

import math
import time
from typing import Any, Callable, Iterable

import numpy as np

from ardds.evalset import Case
from ardds.profile import Profile


def wilson_ci95(hits: int, n: int, z: float = 1.959963984540054) -> list[float]:
    """Compute 95% Wilson score confidence interval for a binomial proportion."""
    if n <= 0:
        return [0.0, 0.0]
    p = hits / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)
    return [max(0.0, center - half), min(1.0, center + half)]


def pessimistic_rank(ranked: list[tuple[str, float]], target_disease: str) -> int:
    """Return 1-based pessimistic rank (count of diseases with score >= target's score)."""
    target_score: float | None = None
    for dis, score in ranked:
        if dis == target_disease:
            target_score = score
            break
    if target_score is None:
        return len(ranked) + 1
    return sum(1 for _, score in ranked if score >= target_score)


def summarize_ranks(ranks: list[int], latencies_ms: list[float]) -> dict[str, Any]:
    """Aggregate per-case pessimistic ranks and latencies into standard metrics dict."""
    n = len(ranks)
    if n == 0:
        return {
            "n": 0,
            "top1": 0.0,
            "top3": 0.0,
            "top5": 0.0,
            "mrr": 0.0,
            "ci95_top5": [0.0, 0.0],
            "latency_ms": {"p50": 0.0, "p95": 0.0, "mean": 0.0},
        }
    t1 = sum(1 for r in ranks if r <= 1)
    t3 = sum(1 for r in ranks if r <= 3)
    t5 = sum(1 for r in ranks if r <= 5)
    mrr = sum(1.0 / r for r in ranks) / n
    lat_arr = np.asarray(latencies_ms, dtype=float)
    return {
        "n": n,
        "top1": t1 / n,
        "top3": t3 / n,
        "top5": t5 / n,
        "mrr": mrr,
        "ci95_top5": wilson_ci95(t5, n),
        "latency_ms": {
            "p50": float(np.percentile(lat_arr, 50)),
            "p95": float(np.percentile(lat_arr, 95)),
            "mean": float(np.mean(lat_arr)),
        },
    }


def evaluate(
    cases: Iterable[Case],
    ranker_fn: Callable[[Profile], list[tuple[str, float]]],
) -> dict[str, Any]:
    """Evaluate ranker_fn(profile) -> [(dis, score)] on cases using pessimistic ties."""
    ranks: list[int] = []
    latencies_ms: list[float] = []
    for case in cases:
        profile = case.to_profile()
        t0 = time.perf_counter()
        ranked = ranker_fn(profile)
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        ranks.append(pessimistic_rank(ranked, case.disease))
    return summarize_ranks(ranks, latencies_ms)
