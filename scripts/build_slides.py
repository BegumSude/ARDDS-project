#!/usr/bin/env python3
"""Build the final presentation (M5-07): reports/final/Team03_Final_Presentation.pptx.

12 slides (16:9) built with python-pptx from the final report and result files. Formulas are
rendered from LaTeX with matplotlib mathtext; the results chart is a native PowerPoint chart.
Every slide carries speaker notes.

Usage:
    .venv/bin/python scripts/build_slides.py            # pptx + PDF (Microsoft PowerPoint for PDF)
    .venv/bin/python scripts/build_slides.py --no-pdf
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.chart.data import CategoryChartData  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FINAL = ROOT / "reports" / "final"
FIG = FINAL / "fig"
BUILD = FINAL / "slides_build"
OUT = FINAL / "Team03_Final_Presentation.pptx"
OUT_PDF = FINAL / "Team03_Final_Presentation.pdf"

# Palette: deep ink + clinical teal, coral only for FAIL / warnings.
INK = RGBColor(0x14, 0x21, 0x3D)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
MINT = RGBColor(0x5F, 0xD3, 0xC6)
CARD = RGBColor(0xEE, 0xF5, 0xF5)
CORAL = RGBColor(0xC8, 0x3E, 0x4D)
CORAL_BG = RGBColor(0xFB, 0xEA, 0xEC)
GREY = RGBColor(0x5B, 0x67, 0x77)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEAD = "Cambria"
BODY = "Calibri"

TEAM = [
    ("Osman Buğra Örten", "Software and data lead"),
    ("Nisa Bozkurt", "Systems lead"),
    ("Melisa Abdelrahman", "Human factors and validation"),
    ("Begüm Sude Bölükbaş", "Coordinator, UI and assistant"),
    ("Berra Günnur Bora", "Clinical and biomedical validation"),
]


# ------------------------------------------------------------------------------------------
# helpers
# ------------------------------------------------------------------------------------------
def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, name=None, spacing_after=0, line=1.0):
    """Add a text box. `runs` is a string, or a list of paragraphs; a paragraph is a string or a
    list of (text, {bold, color, size, italic, font}) tuples."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    paragraphs = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(spacing_after)
        p.line_spacing = line
        parts = [(para, {})] if isinstance(para, str) else para
        for t, opt in parts:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = opt.get("font", font)
            f.size = Pt(opt.get("size", size))
            f.bold = opt.get("bold", bold)
            f.italic = opt.get("italic", False)
            f.color.rgb = opt.get("color", color)
    return box


def card(slide, x, y, w, h, fill=CARD, name=None, radius=0.08):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = radius
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    if name:
        shp.name = name
    return shp


def badge(slide, x, y, label, d=0.5, fill=TEAL, color=WHITE, size=16):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = fill
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = BODY, Pt(size), True, color
    return c


def picture(slide, path, x, y, w=None, h=None, name=None):
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                   Inches(w) if w else None, Inches(h) if h else None)
    pic.name = name or path.stem
    return pic


def fit(path: Path, max_w: float, max_h: float) -> tuple[float, float]:
    w, h = Image.open(path).size
    scale = min(max_w / w, max_h / h)
    return w * scale, h * scale


def title(slide, t, kicker=None, dark=False):
    if kicker:
        text(slide, 0.6, 0.35, 12.1, 0.3, kicker.upper(), size=12, bold=True,
             color=MINT if dark else TEAL, name="kicker")
    text(slide, 0.6, 0.62, 12.1, 0.9, t, size=30, bold=True, font=HEAD,
         color=WHITE if dark else INK, name="title", anchor=MSO_ANCHOR.TOP)


def footer(slide, n, dark=False):
    text(slide, 0.6, 7.05, 8, 0.25, "ARDDS · Team 03 · Not a diagnosis · Research use only", size=10,
         color=MINT if dark else GREY, name="footer")
    text(slide, 11.73, 7.05, 1.0, 0.25, str(n), size=10, color=MINT if dark else GREY,
         align=PP_ALIGN.RIGHT, name="slide number")


def background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def notes(slide, t):
    slide.notes_slide.notes_text_frame.text = t


def render_formula(latex: str, name: str, size: int = 24) -> Path:
    BUILD.mkdir(parents=True, exist_ok=True)
    out = BUILD / f"{name}.png"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${latex}$", fontsize=size, color="#14213D")
    fig.savefig(out, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return out


# ------------------------------------------------------------------------------------------
# slides
# ------------------------------------------------------------------------------------------
def s01_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s, INK)
    text(s, 0.7, 0.9, 7.4, 0.4, "INTERDISCIPLINARY DESIGN PROJECT · FINAL PROJECT", size=13, bold=True, color=MINT)
    text(s, 0.7, 1.45, 7.4, 1.1, "ARDDS", size=60, bold=True, font=HEAD, color=WHITE)
    text(s, 0.7, 2.55, 7.4, 1.0, "AI-Assisted Rare Disease Decision Support", size=26, font=HEAD, color=WHITE)
    text(s, 0.7, 3.45, 7.2, 0.8, "A local, transparent tool that ranks rare diseases from a clinician's "
         "phenotype findings and shows the evidence behind every candidate.", size=16, color=MINT)
    team = [[("Team 03", {"bold": True, "color": WHITE, "size": 15})]]
    team += [[(n, {"color": WHITE, "size": 14})] for n, _ in TEAM]
    text(s, 0.7, 4.45, 4.5, 2.2, team, spacing_after=2)
    text(s, 5.0, 4.45, 3.2, 1.2, [[("Instructor", {"bold": True, "color": WHITE, "size": 15})],
                                  [("Dr. Naim Mahmood Musleh Ajlouni", {"color": WHITE, "size": 14})],
                                  [("13 December 2026", {"color": MINT, "size": 14})]], spacing_after=2)
    path = FIG / "ui_results.png"
    w, h = fit(path, 4.2, 6.4)
    card(s, 13.333 - 0.6 - w - 0.12, 0.48, w + 0.24, h + 0.24, fill=RGBColor(0x22, 0x33, 0x55), radius=0.04)
    picture(s, path, 13.333 - 0.6 - w, 0.6, w=w, h=h, name="ARDDS candidate panel screenshot")
    notes(s, "Hello, we are Team 03. ARDDS is a software prototype that helps a physician think about "
             "possible rare diseases. The physician enters findings; ARDDS maps them to the Human Phenotype "
             "Ontology, ranks all 8,465 OMIM rare diseases and shows, for each of the top five, which findings "
             "match, which conflict and which are not recorded. It never gives a diagnosis. On the right is the "
             "real candidate panel of the final prototype.")


def s02_problem(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "Diagnosis takes years; a consultation takes minutes", "Problem and real need")
    stats = [
        ("4.7 years", "average time to an accurate rare-disease diagnosis in Europe [5]"),
        ("10–15 min", "typical consultation in which a multi-system pattern must be noticed"),
        ("8,465", "OMIM rare diseases with HPO phenotype annotations to compare against"),
    ]
    for i, (big, small) in enumerate(stats):
        x = 0.6 + i * 4.1
        card(s, x, 1.85, 3.8, 2.35, name=f"stat {big}")
        text(s, x + 0.35, 2.1, 3.1, 0.9, big, size=44, bold=True, font=HEAD, color=TEAL)
        text(s, x + 0.35, 3.05, 3.1, 1.0, small, size=15, color=INK)
    text(s, 0.6, 4.55, 12.1, 0.4, "Real need", size=18, bold=True, color=TEAL)
    text(s, 0.6, 4.95, 12.1, 1.0,
         "The bottleneck is not missing tests but late recognition of a phenotype pattern. A non-specialist "
         "needs to see which rare diseases fit the findings, and why, without being told a diagnosis.",
         size=17, color=INK, line=1.1)
    text(s, 0.6, 6.05, 12.1, 0.6,
         [[("Users: ", {"bold": True}), ("pediatricians, pediatric neurologists and clinical geneticists; "
                                         "general practitioners screening red flags for referral.", {})]],
         size=15, color=GREY)
    footer(s, n)
    notes(s, "Patients with rare diseases in Europe wait on average 4.7 years for a correct diagnosis. "
             "In many encounters the problem is not that a test is missing, it is that the multi-system pattern "
             "is not recognised in a 10 to 15 minute visit. There are 8,465 OMIM rare diseases with HPO "
             "annotations, far too many to keep in mind. So the real need is decision support that shows which "
             "diseases fit and why, while leaving the decision to the physician.")


def s03_solution(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "From findings to five explained candidates in four steps", "What ARDDS does")
    steps = [
        ("Enter findings", "Type an English finding or pick one of 44 common findings with Turkish labels; "
                           "ARDDS suggests HPO terms."),
        ("Confirm the profile", "Every term is confirmed by the clinician and marked present, absent or "
                                "unknown."),
        ("Rank all diseases", "The C2 engine scores all 8,465 OMIM diseases and re-ranks after every edit."),
        ("Review the evidence", "Top 5 with matched, conflicting and not-recorded findings, plus genes as "
                                "reference information."),
    ]
    w = 2.75
    for i, (head, body) in enumerate(steps):
        x = 0.6 + i * (w + 0.37)
        card(s, x, 1.85, w, 2.9, name=f"step {i + 1}")
        badge(s, x + 0.3, 2.1, str(i + 1))
        text(s, x + 0.3, 2.8, w - 0.55, 0.45, head, size=18, bold=True, color=INK)
        text(s, x + 0.3, 3.3, w - 0.55, 1.4, body, size=14, color=INK, line=1.05)
        if i < 3:
            arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + w + 0.07), Inches(3.15),
                                       Inches(0.24), Inches(0.3))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = MINT
            arrow.line.fill.background()
    text(s, 0.6, 5.1, 12.1, 0.4, "Built-in guard rails", size=18, bold=True, color=TEAL)
    rails = ["“Not a diagnosis · Research use only” on every screen",
             "Abstains when fewer than 2 findings are present",
             "No percentage or probability scores",
             "No test recommendations; genes shown with source and version"]
    for i, r in enumerate(rails):
        x = 0.6 + i * 3.08
        card(s, x, 5.55, 2.9, 1.15, fill=WHITE, name=f"rail {i + 1}").line.color.rgb = MINT
        text(s, x + 0.2, 5.65, 2.5, 0.95, r, size=14, color=INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, n)
    notes(s, "The workflow has four steps. The clinician types findings in English, or picks from 44 common "
             "findings that also have Turkish labels, and ARDDS suggests HPO terms. The clinician confirms each "
             "term as present, absent or unknown. The engine ranks all OMIM diseases and updates after every "
             "change. Finally the clinician reviews five candidates with their evidence. Four guard rails are "
             "always on: the disclaimer, abstention with fewer than two present findings, no percentages, and no "
             "test recommendations.")


def s04_requirements(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "7 of 9 requirements pass; R1 and R3 fall short", "Verification against R1–R9")
    reqs = [
        ("R1", "HPO term suggestion", "Top-3 73.0% (target ≥ 85%)", False),
        ("R2", "Three-state editing", "100% of terms editable", True),
        ("R3", "Neuro Top-5 and CI vs. C1", "28.71%, CIs overlap C1", False),
        ("R4", "≤ 5 candidates, abstention", "100% correct behavior", True),
        ("R5", "Three evidence lists", "250/250 real cases", True),
        ("R6", "Re-ranking latency", "p95 17.65 ms (< 2,000 ms)", True),
        ("R7", "Attributed genes, no tests", "0 unattributed entries", True),
        ("R8", "Disclaimers, no % scores", "0 % or probability strings", True),
        ("R9", "Labels kept out of ranker", "0 label fields", True),
    ]
    cw, ch = 3.9, 1.55
    for i, (rid, name, measured, ok) in enumerate(reqs):
        x = 0.6 + (i % 3) * (cw + 0.2)
        y = 1.8 + (i // 3) * (ch + 0.2)
        card(s, x, y, cw, ch, fill=CARD if ok else CORAL_BG, name=f"{rid} card")
        text(s, x + 0.25, y + 0.2, 0.8, 0.4, rid, size=20, bold=True, font=HEAD, color=TEAL if ok else CORAL)
        verdict = card(s, x + cw - 1.15, y + 0.2, 0.9, 0.36, fill=TEAL if ok else CORAL, radius=0.5)
        verdict.name = f"{rid} verdict"
        tf = verdict.text_frame
        tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = "PASS" if ok else "FAIL"
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = BODY, Pt(12), True, WHITE
        text(s, x + 0.25, y + 0.65, cw - 0.5, 0.4, name, size=16, bold=True, color=INK)
        text(s, x + 0.25, y + 1.03, cw - 0.5, 0.4, measured, size=14, color=GREY)
    footer(s, n)
    notes(s, "We verified nine formal requirements. Seven pass. R2, R4, R5, R7, R8 and R9 are about safe "
             "behavior and are checked by automated tests; R6, latency, passes by two orders of magnitude. "
             "Two fail and we report them openly: R1, term search reaches 73 percent Top-3 against an "
             "85 percent target, up from 58 percent after we added local biomedical semantic search, and R3, nervous-system recall, which we explain on the results slide. "
             "108 automated tests pass.")


def s05_architecture(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "A local, layered system with no network calls at runtime", "System design")
    path = FIG / "architecture.png"
    w, h = fit(path, 7.4, 4.9)
    picture(s, path, 0.6, 1.8, w=w, h=h, name="architecture diagram")
    points = [
        ("Runs on a laptop", "Python package plus a Streamlit web UI on localhost; no hardware."),
        ("Private by default", "Zero outbound requests and no patient data written to disk or logs."),
        ("Reproducible", "HPO release v2026-09-01 pinned by SHA-256; ranker configuration frozen by hash."),
        ("Honest evaluation", "The evaluation harness calls the same rank() function as the UI."),
    ]
    y = 1.8
    for i, (head, body) in enumerate(points):
        badge(s, 8.35, y + 0.03, str(i + 1), d=0.42, size=14)
        text(s, 8.95, y, 3.8, 0.35, head, size=16, bold=True, color=INK)
        text(s, 8.95, y + 0.37, 3.8, 0.8, body, size=14, color=GREY)
        y += 1.25
    footer(s, n)
    notes(s, "ARDDS is software only. Everything runs locally: a Python package with single-purpose modules "
             "for the ontology, annotations, search, profile, ranking, explanation and genes, behind a Streamlit "
             "interface on localhost. In the default configuration it makes no outbound network request and "
             "writes no patient data. The HPO files are pinned by release and hash and the ranker configuration "
             "is frozen, so every number in the report can be reproduced. The evaluation harness calls exactly "
             "the same rank function as the interface.")


def s06_method(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "C2 scores shared findings by how specific they are", "Ranking method")
    formulas = [
        ("Information content of an HPO term", r"IC(t) = -\ln\left(\frac{n(t)}{N}\right)", "ic"),
        ("C2 score (selected)", r"\mathrm{Score}_{C2}(A,d) = \sum_{t \in A \cap D_d} IC(t)", "c2"),
        ("C1 baseline (Jaccard)", r"\mathrm{Score}_{C1}(O,d) = \frac{|O \cap R_d|}{|O \cup R_d|}", "c1"),
    ]
    y = 1.8
    for label, latex, key in formulas:
        card(s, 0.6, y, 6.2, 1.45, name=f"formula {key}")
        text(s, 0.85, y + 0.15, 5.7, 0.35, label, size=14, bold=True, color=TEAL)
        img = render_formula(latex, f"formula_{key}")
        fw, fh = fit(img, 5.6, 0.8)
        picture(s, img, 0.85, y + 0.52, w=fw, h=fh, name=f"{key} formula")
        y += 1.65
    points = [
        [("Specific findings weigh more. ", {"bold": True}),
         ("A term shared by few diseases has a high IC; n(t) counts diseases annotated with t or a descendant.", {})],
        [("The hierarchy counts. ", {"bold": True}),
         ("Patient and disease terms include their ancestors, so “focal seizure” still matches a disease annotated "
          "with “seizure”.", {})],
        [("Simplest setting won. ", {"bold": True}),
         ("A 16-condition ablation on the development split selected A01: no frequency weighting, no absent "
          "penalty, no normalization.", {})],
        [("Ties are disclosed. ", {"bold": True}),
         ("Generic profiles tie many diseases (817 for seizure + microcephaly); the UI says so.", {})],
    ]
    text(s, 7.3, 1.85, 5.45, 4.9, points, size=15, color=INK, spacing_after=12, line=1.05)
    footer(s, n)
    notes(s, "This is the AI part of ARDDS: knowledge-based reasoning over the HPO ontology. Each term gets an "
             "information content: the fewer diseases share it, the more it counts. The C2 score of a disease is "
             "the sum of the information content of the patient's terms, including their ancestors, that the "
             "disease also has. The baseline C1 is plain Jaccard overlap without the hierarchy. We tested 16 "
             "variants on the development split only, and the simplest one won, so we froze it. A weakness we "
             "disclose: generic profiles produce large ties.")


def s07_evaluation(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "Evaluation split by publication, test set scored once", "Leakage-aware evaluation")
    card(s, 0.6, 1.8, 4.6, 1.75, name="leakage share")
    text(s, 0.85, 1.95, 4.2, 0.75, "74.6%", size=40, bold=True, font=HEAD, color=CORAL)
    text(s, 0.85, 2.72, 4.2, 0.75, "of Phenopacket cases come from a paper that HPO also used to annotate "
                                   "the disease", size=14, color=INK)
    card(s, 0.6, 3.7, 4.6, 1.75, name="leakage effect")
    text(s, 0.85, 3.85, 4.2, 0.75, "+35.40 pp", size=40, bold=True, font=HEAD, color=CORAL)
    text(s, 0.85, 4.62, 4.2, 0.75, "Top-5 gap on the test split between overlapping and "
                                   "disjoint cases (79.35% vs. 43.95%)", size=14, color=INK)
    flow = ["10,345 cases", "PMID split: 7,509 dev / 2,836 test, 0 shared papers",
            "Tuning on dev only", "Locked test run once"]
    y = 5.65
    x = 0.6
    widths = [1.85, 4.5, 2.05, 2.71]
    for i, (label, w) in enumerate(zip(flow, widths)):
        box = card(s, x, y, w, 0.75, fill=TEAL, name=f"flow {i + 1}")
        tf = box.text_frame
        tf.margin_left = tf.margin_right = Inches(0.1)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = BODY, Pt(14), True, WHITE
        x += w
        if i < 3:
            arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 0.06), Inches(y + 0.24),
                                       Inches(0.22), Inches(0.27))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = MINT
            arrow.line.fill.background()
            x += 0.34
    path = FIG / "leakage.png"
    w, h = fit(path, 7.2, 3.65)
    picture(s, path, 13.333 - 0.6 - w, 1.8, w=w, h=h, name="leakage figure")
    footer(s, n)
    notes(s, "A key finding from Assignment 2: three quarters of the public benchmark cases come from papers "
             "that HPO itself used to build the disease annotations. Testing on them would measure memorisation. "
             "Including them inflates Top-5 recall by 35 percentage points on our test split. So we split all "
             "10,345 cases by publication, tuned only on the development part, froze the configuration, and "
             "scored the locked test split exactly once; the code blocks a second run.")


def s08_results(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "C2 roughly doubles C1, yet R3 still fails", "Results on the locked test split")
    res = json.loads((ROOT / "reports" / "test_final.json").read_text(encoding="utf-8"))["results"]
    subsets = [("all", "All test cases"), ("disjoint", "Publication-disjoint"),
               ("neuro_disjoint", "Nervous system, disjoint")]
    data = CategoryChartData()
    data.categories = [label for _, label in subsets]
    for method in ("c1", "c2"):
        vals = [round(res[method]["subsets"][k]["top5"] * 100, 2) for k, _ in subsets]
        data.add_series("C1 Jaccard baseline" if method == "c1" else "C2 propagated IC", vals)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.75), Inches(7.3),
                            Inches(5.0), data)
    gf.name = "Top-5 recall chart"
    chart = gf.chart
    chart.has_title = True
    chart.chart_title.text_frame.text = "Top-5 recall (%)"
    tp = chart.chart_title.text_frame.paragraphs[0]
    tp.runs[0].font.size, tp.runs[0].font.bold, tp.runs[0].font.name = Pt(14), True, BODY
    tp.runs[0].font.color.rgb = INK
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.size, chart.legend.font.name = Pt(12), BODY
    chart.legend.font.color.rgb = INK
    for series, color in zip(chart.series, (RGBColor(0x9A, 0xA5, 0xB1), TEAL)):
        series.format.fill.solid()
        series.format.fill.fore_color.rgb = color
    plot = chart.plots[0]
    plot.gap_width = 70
    plot.overlap = -10
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size, dl.font.name = Pt(12), BODY
    dl.font.color.rgb = INK
    # Explicit label text: a number format would follow the viewer's locale (decimal comma in Turkish).
    for series, method in zip(chart.series, ("c1", "c2")):
        for i, (key, _) in enumerate(subsets):
            label = series.points[i].data_label
            label.position = XL_LABEL_POSITION.OUTSIDE_END
            tf = label.text_frame
            tf.text = f'{res[method]["subsets"][key]["top5"] * 100:.2f}%'
            run = tf.paragraphs[0].runs[0]
            run.font.size, run.font.name, run.font.color.rgb = Pt(12), BODY, INK
    va = chart.value_axis
    va.maximum_scale, va.minimum_scale = 90, 0
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xDD, 0xE3, 0xE8)
    va.format.line.fill.background()
    va.tick_labels.font.size, va.tick_labels.font.name = Pt(11), BODY
    va.tick_labels.font.color.rgb = GREY
    ca = chart.category_axis
    ca.tick_labels.font.size, ca.tick_labels.font.name = Pt(12), BODY
    ca.tick_labels.font.color.rgb = INK
    ca.format.line.color.rgb = RGBColor(0xC5, 0xCD, 0xD5)

    card(s, 8.3, 1.75, 4.43, 3.05, fill=CORAL_BG, name="R3 verdict")
    text(s, 8.55, 1.95, 4.0, 0.35, "R3 · FAIL", size=16, bold=True, color=CORAL)
    text(s, 8.55, 2.35, 4.0, 0.7, "28.71% vs. 15.84%", size=30, bold=True, font=HEAD, color=INK)
    text(s, 8.55, 3.05, 4.0, 1.7, "Above the 20% target, but the 95% intervals overlap (C2 20.80–38.19%, "
                                  "C1 9.99–24.19%) and only 101 cases from 39 papers are in this subset.",
         size=14, color=INK, line=1.05)
    card(s, 8.3, 4.95, 4.43, 1.8, name="larger sets")
    text(s, 8.55, 5.12, 4.0, 0.35, "Larger nervous-system sets", size=16, bold=True, color=TEAL)
    text(s, 8.55, 5.5, 4.0, 1.2, [[("Development 14.75% · full corpus 16.23%", {"bold": True})],
                                  [("The expected recall is below 20%, so R3 is reported as FAIL.", {})]],
         size=14, color=INK, spacing_after=4)
    footer(s, n)
    notes(s, "On the locked test split C2 reaches 74 percent Top-5 on all cases and 44 percent on "
             "publication-disjoint cases, roughly double the Jaccard baseline. The requirement R3 targets "
             "nervous-system disjoint cases: 28.71 percent against 15.84. That looks like a pass, but the "
             "confidence intervals overlap, and the subset is small and clustered: 101 cases from 39 papers. "
             "On the larger development and full-corpus sets the same frozen method reaches only 14.75 and "
             "16.23 percent. So we report R3 honestly as FAIL and did not tune on the test set.")


def s09_interface(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "The interface shows evidence, not verdicts", "Prototype")
    a = FIG / "ui_input.png"
    aw, ah = fit(a, 4.6, 5.0)
    picture(s, a, 0.6, 1.75, w=aw, h=ah, name="input screen")
    b = FIG / "ui_results.png"
    bw, bh = fit(b, 3.0, 5.0)
    picture(s, b, 0.6 + aw + 0.25, 1.75, w=bw, h=bh, name="candidate panel")
    x = 0.6 + aw + 0.25 + bw + 0.4
    wcol = 13.333 - 0.6 - x
    card(s, x, 1.75, wcol, 1.6, name="latency stat")
    text(s, x + 0.25, 1.9, wcol - 0.5, 0.75, "17.65 ms", size=36, bold=True, font=HEAD, color=TEAL)
    text(s, x + 0.25, 2.65, wcol - 0.5, 0.65, "p95 re-ranking time over 1,000 queries (target < 2,000 ms)",
         size=13, color=INK)
    items = [
        [("Three panels: ", {"bold": True}), ("add findings, patient findings, candidates.", {})],
        [("Each card explains its rank: ", {"bold": True}), ("matched, conflicting and not-recorded findings.", {})],
        [("Rank changes ", {"bold": True}), ("(↑, ↓, new) appear after every edit.", {})],
        [("Ties and data versions ", {"bold": True}), ("are shown on screen.", {})],
    ]
    text(s, x, 3.6, wcol, 3.2, items, size=14, color=INK, spacing_after=9, line=1.05)
    footer(s, n)
    notes(s, "Here is the final interface, redesigned by Begüm. On the left the clinician adds findings and "
             "sets their status; on the right the candidate list updates live. Each card explains its rank with "
             "matched, conflicting and not-recorded findings, and the gene panel is shown as reference "
             "information with its source. Re-ranking takes 17.65 milliseconds at the 95th percentile. "
             "[LIVE DEMO, about 3 minutes: follow reports/final/demo_script.md.]")


def s10_safety(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "Safety by design, and a clear answer to “where is the AI?”", "Safety, ethics and AI")
    hazards = [
        ("Automation bias", "No % or probability; persistent disclaimer"),
        ("Missed disease", "“A disease not listed is not excluded”"),
        ("Missing ≠ absent", "Three-state model; unknown never conflicts"),
        ("Wrong HPO mapping", "Clinician confirms and can edit every term"),
        ("Unverified tests", "Genes as cited reference only; no test advice"),
        ("Data drift", "Pinned HPO release, hashes, frozen config"),
    ]
    cw, ch = 3.4, 1.45
    for i, (risk, mitigation) in enumerate(hazards):
        x = 0.6 + (i % 2) * (cw + 0.2)
        y = 1.8 + (i // 2) * (ch + 0.18)
        card(s, x, y, cw, ch, name=f"hazard {i + 1}")
        text(s, x + 0.22, y + 0.15, cw - 0.4, 0.35, risk, size=15, bold=True, color=CORAL)
        text(s, x + 0.22, y + 0.53, cw - 0.4, 0.85, mitigation, size=14, color=INK, line=1.05)
    text(s, 0.6, 6.7, 7.0, 0.3, "Clinical use would make ARDDS a medical device (EU MDR Rule 11, Class IIa or higher).",
         size=12, color=GREY)
    x = 7.85
    card(s, x, 1.8, 4.88, 4.7, fill=INK, name="where is the AI")
    text(s, x + 0.3, 2.0, 4.3, 0.4, "Where is the AI?", size=20, bold=True, font=HEAD, color=WHITE)
    text(s, x + 0.3, 2.55, 4.3, 3.9, [
        [("Ranking: knowledge-based AI. ", {"bold": True, "color": MINT}),
         ("C2 reasons over the HPO ontology; deterministic, explainable, no LLM.", {"color": WHITE})],
        [("Optional assistant: LLM, off by default. ", {"bold": True, "color": MINT}),
         ("Explains the on-screen result (Gemini in our setup); cannot change the ranking, must cite "
          "retrieved sources, refuses diagnosis, test and treatment questions.", {"color": WHITE})],
        [("Not evaluated with a real model ", {"bold": True, "color": MINT}),
         ("and not part of R1–R9.", {"color": WHITE})],
    ], size=14, spacing_after=10, line=1.05)
    footer(s, n)
    notes(s, "Each known hazard of decision support has a concrete mitigation: no percentages against "
             "automation bias, an explicit note that unlisted diseases are not excluded, a three-state model so "
             "missing is never read as absent, clinician confirmation of every term, genes only as cited "
             "reference, and pinned data. Where is the AI? The ranking itself is knowledge-based AI over the "
             "ontology, with no language model. An optional assistant, off by default, uses an LLM only to "
             "explain the result; it cannot change the ranking and we did not evaluate it with a real model.")


def s11_limits(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title(s, "What limits ARDDS today, and what comes next", "Limitations and future work")
    cols = [
        ("Limitations", CORAL, CORAL_BG, [
            "Search confuses close HPO terms (R1: 73.0% Top-3)",
            "Small, clustered nervous-system test set (R3)",
            "Score ties on generic profiles",
            "No clinician usability study yet",
            "English-first input; phenotype only",
            "Optional LLM assistant not evaluated",
        ]),
        ("Future work", TEAL, CARD, [
            "Fine-tune term search on HPO synonyms",
            "Clinician validation and SUS study (target ≥ 70)",
            "Stratified group k-fold by paper and organ system",
            "Validated Turkish clinical front end",
            "Likelihood-ratio and variant hooks (LIRICAL, Exomiser)",
            "Tie-breaking by unexplained disease features",
        ]),
    ]
    for i, (head, color, fill, items) in enumerate(cols):
        x = 0.6 + i * 6.15
        card(s, x, 1.8, 5.95, 4.95, fill=fill, name=head)
        text(s, x + 0.35, 2.0, 5.3, 0.45, head, size=20, bold=True, font=HEAD, color=color)
        for j, item in enumerate(items):
            y = 2.65 + j * 0.66
            badge(s, x + 0.35, y - 0.05, str(j + 1), d=0.36, fill=color, size=12)
            text(s, x + 0.9, y, 4.85, 0.6, item, size=15, color=INK, anchor=MSO_ANCHOR.TOP)
    footer(s, n)
    notes(s, "The main limits: term search still confuses closely related HPO terms even with a biomedical model, the nervous-system test set is "
             "small and clustered, generic profiles tie, we had no clinicians for a usability study, input is "
             "English-first, and the optional assistant was not evaluated. Each one maps to a next step: "
             "fine-tuned term search, a clinician and SUS study with the protocol we already prepared, grouped "
             "cross-validation, a validated Turkish layer, and genomic hooks in the style of LIRICAL and "
             "Exomiser, each behind clinical validation.")


def s12_conclusion(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    background(s, INK)
    title(s, "Transparent support, honestly evaluated", "Conclusion", dark=True)
    takeaways = [
        ("A working local prototype", "From findings to five explained candidates in milliseconds, without "
                                      "a diagnosis claim."),
        ("Evaluation we can defend", "Publication-disjoint split, one locked test run, 7 of 9 requirements "
                                     "pass, two failures reported."),
        ("A clear path forward", "Semantic search and clinician validation are the next steps."),
    ]
    for i, (head, body) in enumerate(takeaways):
        y = 1.85 + i * 1.2
        badge(s, 0.6, y + 0.05, str(i + 1), d=0.55, fill=MINT, color=INK, size=18)
        text(s, 1.4, y, 6.3, 0.45, head, size=20, bold=True, color=WHITE)
        text(s, 1.4, y + 0.45, 6.3, 0.7, body, size=15, color=MINT)
    card(s, 8.2, 1.85, 4.53, 2.75, fill=RGBColor(0x22, 0x33, 0x55), name="team")
    text(s, 8.5, 2.05, 4.0, 0.4, "Team 03", size=18, bold=True, font=HEAD, color=WHITE)
    rows = [[(name, {"bold": True, "color": WHITE, "size": 14}), (f"  {role}", {"color": MINT, "size": 12})]
            for name, role in TEAM]
    text(s, 8.5, 2.55, 4.0, 2.7, rows, spacing_after=6)
    text(s, 0.6, 5.75, 12.1, 0.8, "Thank you · Questions", size=36, bold=True, font=HEAD, color=WHITE)
    footer(s, n, dark=True)
    notes(s, "To conclude: ARDDS is a working local prototype that turns findings into five explained "
             "candidates without claiming a diagnosis. Our evaluation is one we can defend: split by "
             "publication, tested once, with two failures reported openly. The next steps are semantic search "
             "and clinician validation. Thank you; we are happy to take questions.")


def build() -> int:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    prs.core_properties.title = "ARDDS — Final Presentation (Team 03)"
    prs.core_properties.author = "Team 03"
    s01_title(prs)
    for n, fn in enumerate([s02_problem, s03_solution, s04_requirements, s05_architecture, s06_method,
                            s07_evaluation, s08_results, s09_interface, s10_safety, s11_limits,
                            s12_conclusion], start=2):
        fn(prs, n)
    prs.save(OUT)
    return len(prs.slides)


def export_pdf() -> bool:
    """Export with Microsoft PowerPoint. Opening through AppleScript can hang behind PowerPoint's start
    gallery, so the deck is opened with `open -a` and the script waits until it is the active one."""
    name = OUT.name

    def osa(script: str, timeout: int = 120) -> subprocess.CompletedProcess:
        return subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)

    subprocess.run(["open", "-a", "Microsoft PowerPoint", str(OUT)], check=True)
    for _ in range(60):
        res = osa('tell application "Microsoft PowerPoint" to get name of active presentation', 20)
        if res.stdout.strip() == name:
            break
        time.sleep(2)
    else:
        print("PowerPoint did not open the deck in time")
        return False
    res = osa(f'''with timeout of 240 seconds
    tell application "Microsoft PowerPoint"
        save active presentation in (POSIX file "{OUT_PDF}") as save as PDF
        close active presentation saving no
    end tell
end timeout''', 300)
    if res.returncode != 0:
        print(f"PDF export failed: {res.stderr.strip()}")
        return False
    return True


def close_open_copy() -> None:
    """Close the deck in PowerPoint (if it is open) before the file is rewritten."""
    script = f'''if application "Microsoft PowerPoint" is running then
    tell application "Microsoft PowerPoint"
        repeat with p in (every presentation whose name is "{OUT.name}")
            close p saving no
        end repeat
    end tell
end if'''
    subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=60)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()
    if not args.no_pdf:
        close_open_copy()
    count = build()
    print(f"pptx: {OUT.relative_to(ROOT)} | slides {count}")
    if not args.no_pdf:
        if not export_pdf():
            return 1
        print(f"pdf:  {OUT_PDF.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
