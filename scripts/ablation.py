#!/usr/bin/env python3
"""16-condition dev ablation study for C2 ranker hyperparameters (M2-03)."""

from __future__ import annotations

import hashlib
import itertools
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ardds.annotations import load_hpoa
from ardds.eval_metrics import pessimistic_rank, summarize_ranks
from ardds.evalset import NEURO_GROUP_ID, load_cases_cached
from ardds.ontology import load_ontology
from ardds.rank import DEFAULT_CONFIG, rank_all

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"
CASES_DIR = ROOT.parent / "0.1.27"
OUT_JSON = ROOT / "reports" / "ablation_dev.json"
OUT_MD = ROOT / "reports" / "ablation_dev.md"

USE_FREQ_GRID = (False, True)
ABSENT_PENALTY_GRID = (0.0, 0.25, 0.5, 1.0)
NORMALIZE_GRID = ("none", "disease_ic")


def _complexity(cfg: dict[str, Any]) -> tuple[int, float]:
    n_non_default = (
        int(bool(cfg["use_frequency"]))
        + int(float(cfg["absent_penalty"]) > 0.0)
        + int(str(cfg["normalize"]) != "none")
    )
    return (n_non_default, float(cfg["absent_penalty"]))


def main() -> int:
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    all_cases = load_cases_cached(CASES_DIR, onto, ann, DATA_DIR / "cache" / "cases.pkl")
    split = json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))
    c2s = split["case_to_split"]

    # Evaluate on dev disjoint (contains dev neuro_disjoint)
    dev_disjoint = [
        c for c in all_cases if c2s.get(c.id) == "dev" and c.leak == "disjoint"
    ]
    dev_profiles = [(c, c.to_profile()) for c in dev_disjoint]

    grid_results: list[dict[str, Any]] = []
    for i, (use_freq, abs_pen, norm) in enumerate(
        itertools.product(USE_FREQ_GRID, ABSENT_PENALTY_GRID, NORMALIZE_GRID), start=1
    ):
        cfg = {
            "use_frequency": use_freq,
            "freq_floor": DEFAULT_CONFIG["freq_floor"],
            "absent_penalty": abs_pen,
            "normalize": norm,
        }
        disj_ranks: list[int] = []
        disj_lat: list[float] = []
        neuro_ranks: list[int] = []
        neuro_lat: list[float] = []

        for case, prof in dev_profiles:
            t0 = time.perf_counter()
            ranked = rank_all(prof, ann, onto, cfg)
            dt_ms = (time.perf_counter() - t0) * 1000.0
            r = pessimistic_rank(ranked, case.disease)
            disj_ranks.append(r)
            disj_lat.append(dt_ms)
            if case.group == NEURO_GROUP_ID:
                neuro_ranks.append(r)
                neuro_lat.append(dt_ms)

        m_disj = summarize_ranks(disj_ranks, disj_lat)
        m_neuro = summarize_ranks(neuro_ranks, neuro_lat)
        grid_results.append(
            {
                "id": f"A{i:02d}",
                "config": cfg,
                "dev_neuro_disjoint": m_neuro,
                "dev_disjoint": m_disj,
            }
        )
        print(
            f"A{i:02d} freq={str(use_freq):5s} pen={abs_pen:4.2f} norm={norm:10s} | "
            f"neuro_disj Top5={m_neuro['top5']*100:5.2f}% MRR={m_neuro['mrr']:.4f} | "
            f"disj Top5={m_disj['top5']*100:5.2f}%"
        )

    # Selection rule: highest dev neuro_disjoint Top-5 -> highest MRR -> simplest config
    best = min(
        grid_results,
        key=lambda row: (
            -round(row["dev_neuro_disjoint"]["top5"], 8),
            -round(row["dev_neuro_disjoint"]["mrr"], 8),
            _complexity(row["config"]),
        ),
    )
    default_row = next(
        row
        for row in grid_results
        if row["config"]["use_frequency"] is False
        and row["config"]["absent_penalty"] == 0.0
        and row["config"]["normalize"] == "none"
    )

    best_top5 = best["dev_neuro_disjoint"]["top5"]
    best_ci = best["dev_neuro_disjoint"]["ci95_top5"]
    def_top5 = default_row["dev_neuro_disjoint"]["top5"]
    def_ci = default_row["dev_neuro_disjoint"]["ci95_top5"]
    delta_pp = (best_top5 - def_top5) * 100.0

    # Check if CIs overlap (difference within CI)
    ci_overlaps = not (best_ci[0] > def_ci[1] or def_ci[0] > best_ci[1])
    overfit_note = (
        "Aşırı uyum riski: En iyi ayarın dev neuro_disjoint Top-5 %95 güven aralığı "
        f"({best_ci[0]*100:.2f}%–{best_ci[1]*100:.2f}%) varsayılan ayarın %95 güven aralığıyla "
        f"({def_ci[0]*100:.2f}%–{def_ci[1]*100:.2f}%) örtüşmektedir (fark {delta_pp:+.2f} puan)."
        if ci_overlaps
        else (
            "İstatistiksel olarak ayrışan fark: En iyi ayarın %95 GA'sı "
            f"({best_ci[0]*100:.2f}%–{best_ci[1]*100:.2f}%) varsayılan ayarın %95 GA'sı "
            f"({def_ci[0]*100:.2f}%–{def_ci[1]*100:.2f}%) ile örtüşmemektedir (fark {delta_pp:+.2f} puan)."
        )
    )

    # Write selected best config to config/ranker.json, unless the config is frozen (M2-04).
    # After freezing, the ablation may be re-run on dev for the record only; the frozen
    # config must never change (PLAN.md §8, Revizyon 4).
    selected_cfg = best["config"]
    frozen_path = CFG_PATH.with_suffix(".sha256")
    if frozen_path.exists():
        frozen_cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
        if selected_cfg != frozen_cfg:
            print(
                "NOTE: config is frozen; dev-best config differs from frozen config and was NOT written:",
                selected_cfg,
            )
        else:
            print("Config is frozen; dev-best config equals frozen config (not rewritten).")
    else:
        CFG_PATH.write_text(json.dumps(selected_cfg, indent=2) + "\n", encoding="utf-8")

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
        "selection_criterion": "dev neuro_disjoint Top-5 -> MRR -> simplicity",
        "selected_id": best["id"],
        "selected_config": selected_cfg,
        "default_id": default_row["id"],
        "default_config": default_row["config"],
        "delta_neuro_disjoint_top5_pp": round(delta_pp, 4),
        "ci_overlaps_default": ci_overlaps,
        "overfitting_risk_note": overfit_note,
        "grid_results": grid_results,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Markdown report
    lines = [
        "# ARDDS · Dev Ablasyon Raporu (M2-03)",
        "",
        f"- **Tarih (UTC):** {report['generated_at']}",
        f"- **Ölçüt:** dev `neuro_disjoint` (n={best['dev_neuro_disjoint']['n']}) Top-5 → eşitlikte MRR → daha basit ayar.",
        f"- **Seçilen ayar (`{best['id']}`):** `use_frequency={selected_cfg['use_frequency']}`, `freq_floor={selected_cfg['freq_floor']}`, `absent_penalty={selected_cfg['absent_penalty']}`, `normalize={selected_cfg['normalize']}`",
        f"- **Dev `neuro_disjoint` Top-5:** {best_top5*100:.2f}% (95% GA: {best_ci[0]*100:.2f}%–{best_ci[1]*100:.2f}%), MRR={best['dev_neuro_disjoint']['mrr']:.4f}",
        f"- **Varsayılana (`{default_row['id']}`) göre fark:** {delta_pp:+.2f} puan (varsayılan Top-5: {def_top5*100:.2f}%, 95% GA: {def_ci[0]*100:.2f}%–{def_ci[1]*100:.2f}%)",
        f"- **Not:** {overfit_note}",
        "",
        "## 16 Koşuluk Ablasyon Tablosu (Dev Bölmesi)",
        "",
        "| ID | use_freq | absent_pen | normalize | neuro_disj Top-1 | neuro_disj Top-5 | neuro_disj 95% GA | neuro_disj MRR | disjoint Top-5 | p95 (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    sorted_rows = sorted(
        grid_results,
        key=lambda row: (
            -round(row["dev_neuro_disjoint"]["top5"], 8),
            -round(row["dev_neuro_disjoint"]["mrr"], 8),
            _complexity(row["config"]),
        ),
    )
    for row in sorted_rows:
        c = row["config"]
        mn = row["dev_neuro_disjoint"]
        md = row["dev_disjoint"]
        mark = " **(seçilen)**" if row["id"] == best["id"] else (
            " *(varsayılan)*" if row["id"] == default_row["id"] else ""
        )
        lines.append(
            f"| {row['id']}{mark} | {c['use_frequency']} | {c['absent_penalty']} | {c['normalize']} | "
            f"{mn['top1']*100:.2f}% | {mn['top5']*100:.2f}% | "
            f"{mn['ci95_top5'][0]*100:.2f}%–{mn['ci95_top5'][1]*100:.2f}% | "
            f"{mn['mrr']:.4f} | {md['top5']*100:.2f}% | {mn['latency_ms']['p95']:.1f} |"
        )
    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSelected {best['id']} -> {CFG_PATH} | {overfit_note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
