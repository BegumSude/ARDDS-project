#!/usr/bin/env python3
"""Generate publication-quality matplotlib figures for the ARDDS final report (M5-01)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"
FIG_DIR = REPORTS_DIR / "final" / "fig"
SCREENS_DIR = ROOT / "evidence" / "screens"


def _ms2(value: float) -> str:
    """Round half-up to 2 decimals, matching the report text (e.g. 17.645 -> 17.65)."""
    from decimal import ROUND_HALF_UP, Decimal
    return str(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 200,
    }
)

BLUE = "#1F4E79"
TEAL = "#2E8B8B"
GRAY = "#7F8C8D"
ORANGE = "#D97706"
RED = "#B91C1C"
LIGHT_BG = "#F3F6FA"


def make_architecture() -> None:
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(
        5.0,
        5.85,
        "ARDDS Local Software Architecture (Zero External Runtime Network Calls)",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#111827",
    )

    layers = [
        (
            4.55,
            "Client Layer (Local Web Browser — localhost:8501)",
            "Clinician enters English findings, confirms present/absent/unknown profile, views top-5 explained candidates",
            "#E0ECFF",
            BLUE,
        ),
        (
            3.35,
            "Presentation Layer (Streamlit — app/streamlit_app.py · U7–U8)",
            "Input search & 3-state editor | Argo Delphi 2025 red flags | Collapsed explanations | Rank deltas (↑/↓/new) | Disclaimers",
            "#E0F2F1",
            TEAL,
        ),
        (
            2.05,
            "Application Logic Layer (Python Package ardds — src/ardds/ · U2–U6)",
            "ontology.py  |  annotations.py (IC, freq)  |  search.py (IDF-F1)  |  profile.py (R9)  |  rank.py (C1/C2)  |  explain.py  |  genes.py",
            "#FEF3C7",
            ORANGE,
        ),
        (
            0.75,
            "Local Data Layer (Pinned HPO v2026-09-01 — data/ · U1)",
            "hp.obo (20,482 terms)  |  phenotype.hpoa (8,465 OMIM)  |  genes_to_disease.txt  |  VERSIONS.json (SHA-256)  |  ranker.sha256",
            "#F3F4F6",
            "#374151",
        ),
    ]

    for y, title, body, fc, ec in layers:
        rect = patches.FancyBboxPatch(
            (0.4, y),
            7.1,
            0.95,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.6,
        )
        ax.add_patch(rect)
        ax.text(0.6, y + 0.66, title, fontsize=9.8, fontweight="bold", color=ec, va="center")
        ax.text(0.6, y + 0.28, body, fontsize=8.3, color="#1F2937", va="center")

    # Arrows between layers
    for y_top, y_bot in [(4.55, 4.30), (3.35, 3.00), (2.05, 1.70)]:
        ax.annotate(
            "",
            xy=(3.95, y_bot),
            xytext=(3.95, y_top),
            arrowprops=dict(arrowstyle="<->", color="#4B5563", lw=1.4),
        )

    # Evaluation harness side box (Dev-only)
    ev_rect = patches.FancyBboxPatch(
        (7.85, 0.75),
        1.85,
        3.55,
        boxstyle="round,pad=0.06,rounding_size=0.12",
        facecolor="#FEE2E2",
        edgecolor=RED,
        linewidth=1.5,
        linestyle="--",
    )
    ax.add_patch(ev_rect)
    ax.text(
        8.775,
        4.0,
        "Eval Harness\n(Dev Only · U9)",
        ha="center",
        va="center",
        fontsize=9.3,
        fontweight="bold",
        color=RED,
    )
    ax.text(
        8.775,
        2.5,
        "evalset.py\neval_metrics.py\n\nPhenopacket\nStore 0.1.27\n(10,345 cases)\n\nPMID-disjoint\ndev/test split\n\nLabel-free\nProfile (R9)",
        ha="center",
        va="center",
        fontsize=8.0,
        color="#7F1D1D",
    )
    ax.annotate(
        "",
        xy=(7.50, 2.52),
        xytext=(7.85, 2.52),
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.5),
    )

    fig.tight_layout()
    fig.savefig(FIG_DIR / "architecture.png", bbox_inches="tight")
    plt.close(fig)


def make_leakage(test_data: dict, a2_data: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4), sharey=True)
    subsets = [
        ("overlapping", "Overlapping\n(Leaky)"),
        ("disjoint", "Disjoint\n(All Groups)"),
        ("neuro_disjoint", "Neuro\nDisjoint"),
    ]
    x = np.arange(len(subsets))
    w = 0.34

    panels = [
        (axes[0], "Full Corpus Reproduction (n=10,345)", a2_data["results"], False),
        (axes[1], "Locked Test Split (n=2,836)", test_data["results"], True),
    ]

    for ax, title, res, is_nested in panels:
        c1_vals, c1_lo, c1_hi = [], [], []
        c2_vals, c2_lo, c2_hi = [], [], []
        labels = []
        for key, lbl in subsets:
            m1 = res["c1"]["subsets"][key] if is_nested else res["c1"][key]
            m2 = res["c2"]["subsets"][key] if is_nested else res["c2"][key]
            v1, ci1 = m1["top5"] * 100, m1["ci95_top5"]
            v2, ci2 = m2["top5"] * 100, m2["ci95_top5"]
            c1_vals.append(v1)
            c1_lo.append(v1 - ci1[0] * 100)
            c1_hi.append(ci1[1] * 100 - v1)
            c2_vals.append(v2)
            c2_lo.append(v2 - ci2[0] * 100)
            c2_hi.append(ci2[1] * 100 - v2)
            labels.append(f"{lbl}\n(n={m2['n']:,})")

        b1 = ax.bar(
            x - w / 2,
            c1_vals,
            w,
            yerr=[c1_lo, c1_hi],
            capsize=4,
            label="C1 (Jaccard)",
            color=GRAY,
            alpha=0.88,
        )
        b2 = ax.bar(
            x + w / 2,
            c2_vals,
            w,
            yerr=[c2_lo, c2_hi],
            capsize=4,
            label="C2 (Propagated IC)",
            color=BLUE,
            alpha=0.92,
        )
        ax.axhline(20.0, color=RED, linestyle="--", linewidth=1.1, label="R3 Target (20%)")
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=8.8)
        ax.set_ylim(0, 95)
        ax.grid(axis="y", alpha=0.25)

        for bars in (b1, b2):
            for bar in bars:
                h = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    h + 4.0,
                    f"{h:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=7.8,
                    fontweight="bold",
                )

    axes[0].set_ylabel("Top-5 Recall (%) with 95% Wilson CI")
    axes[1].legend(loc="upper right", frameon=True, fontsize=8.5)
    fig.suptitle("Impact of Publication Leakage: C1 vs. C2 Top-5 Recall", fontsize=12.5, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "leakage.png", bbox_inches="tight")
    plt.close(fig)


def make_topk(test_data: dict) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.9), sharey=True)
    subsets = [
        ("all", "Test All"),
        ("disjoint", "Test Disjoint"),
        ("neuro_disjoint", "Test Neuro Disjoint"),
    ]
    ks = [("top1", "Top-1"), ("top3", "Top-3"), ("top5", "Top-5")]
    x = np.arange(len(ks))
    w = 0.34

    for ax, (skey, stitle) in zip(axes, subsets):
        m1 = test_data["results"]["c1"]["subsets"][skey]
        m2 = test_data["results"]["c2"]["subsets"][skey]
        v1 = [m1[k] * 100 for k, _ in ks]
        v2 = [m2[k] * 100 for k, _ in ks]

        b1 = ax.bar(x - w / 2, v1, w, label="C1 (Jaccard)", color=GRAY)
        b2 = ax.bar(x + w / 2, v2, w, label="C2 (Propagated IC)", color=TEAL)
        ax.set_title(f"{stitle} (n={m2['n']:,})")
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl in ks])
        ax.set_ylim(0, 88)
        ax.grid(axis="y", alpha=0.25)

        for bars in (b1, b2):
            for bar in bars:
                h = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    h + 1.5,
                    f"{h:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=8.0,
                )

    axes[0].set_ylabel("Recall (%)")
    axes[2].legend(loc="upper left", frameon=True, fontsize=8.5)
    fig.suptitle("Locked Test Split: Top-1 / Top-3 / Top-5 Recall (C1 vs. C2)", fontsize=12.5, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "topk.png", bbox_inches="tight")
    plt.close(fig)


def make_latency(lat_data: dict) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    metrics = [
        ("Mean", lat_data["mean_ms"]),
        ("p50\n(Median)", lat_data["p50_ms"]),
        ("p95\n(R6 Metric)", lat_data["p95_ms"]),
        ("p99", lat_data["p99_ms"]),
        ("Max", lat_data["max_ms"]),
    ]
    labels = [m[0] for m in metrics]
    vals = [m[1] for m in metrics]
    colors = [TEAL, TEAL, BLUE, ORANGE, GRAY]

    bars = ax.bar(labels, vals, color=colors, width=0.55)
    ax.set_ylabel("Latency (ms)")
    ax.set_title(
        f"R6 Re-ranking Latency Across {lat_data['n_queries']:,} Dev Queries\n"
        f"(rank + explain + genes; p95 = {_ms2(lat_data['p95_ms'])} ms vs. 2,000 ms Target)"
    )
    ax.set_ylim(0, max(vals) * 1.28)
    ax.grid(axis="y", alpha=0.25)

    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.7,
            f"{_ms2(h)} ms",
            ha="center",
            va="bottom",
            fontsize=9.0,
            fontweight="bold",
        )

    ax.annotate(
        "R6 target = 2,000 ms (>110× above measured p95)",
        xy=(2, lat_data["p95_ms"]),
        xytext=(2.0, max(vals) * 1.13),
        ha="center",
        fontsize=9.0,
        color=RED,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEE2E2", edgecolor=RED),
    )

    fig.tight_layout()
    fig.savefig(FIG_DIR / "latency.png", bbox_inches="tight")
    plt.close(fig)


def make_ablation(abl_data: dict) -> None:
    rows = abl_data["grid_results"]
    rows_sorted = sorted(rows, key=lambda r: r["dev_neuro_disjoint"]["top5"])

    labels = []
    neuro_vals = []
    disj_vals = []
    bar_colors = []
    for r in rows_sorted:
        c = r["config"]
        f_tag = "freq" if c["use_frequency"] else "nofreq"
        n_tag = "normIC" if c["normalize"] == "disease_ic" else "raw"
        labels.append(f"{r['id']} ({f_tag}, pen={c['absent_penalty']}, {n_tag})")
        neuro_vals.append(r["dev_neuro_disjoint"]["top5"] * 100)
        disj_vals.append(r["dev_disjoint"]["top5"] * 100)
        bar_colors.append(BLUE if r["id"] == abl_data["selected_id"] else TEAL)

    y = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    ax.barh(y - 0.18, disj_vals, height=0.35, color="#CBD5E1", label="Dev Disjoint Top-5 (n=2,221)")
    bars = ax.barh(y + 0.18, neuro_vals, height=0.35, color=bar_colors, label="Dev Neuro Disjoint Top-5 (n=854)")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.3)
    ax.set_xlabel("Top-5 Recall (%)")
    ax.set_title("16-Condition Development Split Ablation Study (Selected: A01 Simple C2)")
    ax.set_xlim(0, 25)
    ax.grid(axis="x", alpha=0.25)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.3, bar.get_y() + bar.get_height() / 2, f"{w:.2f}%", va="center", fontsize=7.6)

    ax.legend(loc="lower right", frameon=True, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "ablation.png", bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    a2_data = json.loads((REPORTS_DIR / "a2_reproduction.json").read_text(encoding="utf-8"))
    test_data = json.loads((REPORTS_DIR / "test_final.json").read_text(encoding="utf-8"))
    lat_data = json.loads((REPORTS_DIR / "latency.json").read_text(encoding="utf-8"))
    abl_data = json.loads((REPORTS_DIR / "ablation_dev.json").read_text(encoding="utf-8"))

    make_architecture()
    make_leakage(test_data, a2_data)
    make_topk(test_data)
    make_latency(lat_data)
    make_ablation(abl_data)

    # Copy UI screenshots from evidence/screens/
    for fname in ("ui_abstain.png", "ui_input.png", "ui_results.png"):
        src = SCREENS_DIR / fname
        if src.exists():
            shutil.copy2(src, FIG_DIR / fname)

    created = sorted(p.name for p in FIG_DIR.glob("*.png"))
    print(f"Generated {len(created)} PNG files in {FIG_DIR}: {', '.join(created)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
