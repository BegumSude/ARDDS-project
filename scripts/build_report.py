#!/usr/bin/env python3
"""Build the final report (M5-06): reports/final/t*.md -> Team03_FinalReport.docx (+ PDF via Word).

The layout follows the course's Final Project Technical Report template (cover table, declaration,
abstract, lists, Sections 1-11, IEEE references, appendices).

LaTeX formulas in the Markdown ($...$ inline, $$...$$ display) are converted to native Word
equations (Office Math / OMML) by a small built-in converter, so they stay editable in Word.

Markdown conventions used by the sources:
    ## Heading / ### Heading      numbered section (new page) / sub-section
    #### Title                     front-matter title (not in the table of contents)
    Table: caption {#tbl:key}     caption line before a table; tables without it are unnumbered
    ![caption](path){#fig:key}    figure
    $$ latex $$ {#eq:key}         numbered display equation
    {tbl:key} {fig:key} {eq:key}  cross-references -> "Table n", "Figure n", "(n)"
    [@key] [@a; @b]               citations -> IEEE numbers in order of first citation (references.md)
    <!-- TOC -->  <!-- PAGEBREAK -->  <!-- REFERENCES -->

Usage:
    .venv/bin/python scripts/build_report.py            # docx + PDF (Microsoft Word required for PDF)
    .venv/bin/python scripts/build_report.py --no-pdf   # docx only
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FINAL = ROOT / "reports" / "final"
SOURCES = ["t0_front.md", "t1_4.md", "t5_6.md", "t7_8.md", "t9_11.md", "t_appendix.md"]
BIB_FILE = FINAL / "references.md"
OUT_DOCX = FINAL / "Team03_FinalReport.docx"
OUT_PDF = FINAL / "Team03_FinalReport.pdf"

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"
MATH_FONT = "Cambria Math"
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
TEXT_WIDTH_CM = 16.0
MAX_FIG_HEIGHT_CM = 19.5


M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# --------------------------------------------------------------------------------------------
# LaTeX -> OMML (supports the subset used in the report)
# --------------------------------------------------------------------------------------------
SYMBOLS = {
    "in": "∈", "cap": "∩", "cup": "∪", "le": "≤", "ge": "≥", "pm": "±", "times": "×",
    "cdot": "·", "sum": "∑", "qquad": "  ", "quad": " ", ",": " ",
    "{": "{", "}": "}", "_": "_", "|": "‖", "%": "%",
}
FUNCS = {"ln", "log", "exp", "max", "min"}
NARY_STOP = {",", "=", "\\qquad", "\\quad", "\\right", "}"}


def _m(tag: str, **attrs: str) -> etree._Element:
    el = etree.Element(f"{{{M}}}{tag}")
    for k, v in attrs.items():
        el.set(f"{{{M}}}{k}", v)
    return el


def _sub(parent: etree._Element, tag: str, **attrs: str) -> etree._Element:
    el = _m(tag, **attrs)
    parent.append(el)
    return el


def _run(text: str, upright: bool = False, normal: bool = False, script: str | None = None) -> etree._Element:
    r = _m("r")
    if upright or normal or script:
        rpr = _sub(r, "rPr")
        if script:
            _sub(rpr, "scr", val=script)
        if normal:
            _sub(rpr, "nor")
        else:
            _sub(rpr, "sty", val="p")
    wrpr = etree.SubElement(r, f"{{{W}}}rPr")
    fonts = etree.SubElement(wrpr, f"{{{W}}}rFonts")
    for a in ("ascii", "hAnsi", "cs"):
        fonts.set(f"{{{W}}}{a}", MATH_FONT if not normal else BODY_FONT)
    t = _sub(r, "t")
    t.text = text
    if text != text.strip():
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return r


def _tokens(src: str) -> list[str]:
    out, i = [], 0
    while i < len(src):
        c = src[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", src[i:])
            out.append("\\" + m.group(1))
            i += len(m.group(0))
        elif c.isspace():
            i += 1
        else:
            out.append(c)
            i += 1
    return out


class _LatexParser:
    def __init__(self, src: str):
        self.toks = _tokens(src)
        self.i = 0

    def peek(self) -> str | None:
        return self.toks[self.i] if self.i < len(self.toks) else None

    def take(self) -> str:
        tok = self.toks[self.i]
        self.i += 1
        return tok

    def raw_group(self) -> str:
        """Read a {...} group verbatim (for \\text)."""
        assert self.take() == "{"
        depth, parts = 1, []
        while True:
            tok = self.take()
            if tok == "{":
                depth += 1
            elif tok == "}":
                depth -= 1
                if depth == 0:
                    break
            parts.append(tok)
        text = "".join(p[1:] if p in ("\\_", "\\{", "\\}", "\\%") else p for p in parts)
        return text

    def group(self) -> list[etree._Element]:
        if self.peek() == "{":
            self.take()
            return self.seq(stop="}")
        return self.atom() or []

    def seq(self, stop: str | None = None, nary_body: bool = False) -> list[etree._Element]:
        items: list[etree._Element] = []
        while self.peek() is not None and self.peek() != stop:
            if stop is None and self.peek() in ("}", "\\right"):
                break
            if nary_body and items and self._is_stop(self.peek()):
                break
            atom = self.atom()
            if atom is None:
                continue
            items.extend(atom)
        if stop is not None and self.peek() == stop:
            self.take()
        return items

    def _is_stop(self, tok: str) -> bool:
        return tok in NARY_STOP

    def atom(self) -> list[etree._Element] | None:
        tok = self.take()
        base: list[etree._Element]
        if tok == "{":
            base = [self._box(self.seq(stop="}"))]
        elif tok == "\\frac":
            f = _m("f")
            _sub(f, "num").extend(self.group())
            _sub(f, "den").extend(self.group())
            base = [f]
        elif tok == "\\sqrt":
            rad = _m("rad")
            _sub(_sub(rad, "radPr"), "degHide", val="1")
            _sub(rad, "deg")
            _sub(rad, "e").extend(self.group())
            base = [rad]
        elif tok == "\\hat":
            acc = _m("acc")
            _sub(_sub(acc, "accPr"), "chr", val="̂")
            _sub(acc, "e").extend(self.group())
            base = [acc]
        elif tok == "\\left":
            beg = self.take()
            inner = self.seq(stop="\\right")
            end = self.take()
            d = _m("d")
            dpr = _sub(d, "dPr")
            _sub(dpr, "begChr", val=beg.lstrip("\\"))
            _sub(dpr, "endChr", val=end.lstrip("\\"))
            _sub(d, "e").extend(inner)
            base = [d]
        elif tok == "\\text":
            base = [_run(self.raw_group(), normal=True)]
        elif tok == "\\mathbb":
            base = [_run(self.raw_group(), script="double-struck")]
        elif tok == "\\sum":
            return [self._nary("∑")]
        elif tok.startswith("\\") and tok[1:] in FUNCS:
            base = [_run(tok[1:], upright=True)]
        elif tok.startswith("\\") and tok[1:] in SYMBOLS:
            base = [_run(SYMBOLS[tok[1:]])]
        elif tok.startswith("\\"):
            raise ValueError(f"Unsupported LaTeX command: {tok}")
        elif tok == "-":
            base = [_run("−")]
        elif tok in "()[]|=+,<>/'":
            base = [_run(tok)]
        else:
            base = [_run(tok, upright=tok.isdigit())]
        return [self._scripts(base)]

    def _box(self, items: list[etree._Element]) -> etree._Element:
        if len(items) == 1:
            return items[0]
        box = _m("box")
        _sub(box, "e").extend(items)
        return box

    def _limits(self) -> tuple[list[etree._Element] | None, list[etree._Element] | None]:
        sub = sup = None
        while self.peek() in ("_", "^"):
            kind = self.take()
            content = self.group()
            if kind == "_":
                sub = content
            else:
                sup = content
        return sub, sup

    def _scripts(self, base: list[etree._Element]) -> etree._Element:
        sub, sup = self._limits()
        el = self._box(base)
        if sub is None and sup is None:
            return el
        tag = "sSubSup" if sub is not None and sup is not None else ("sSub" if sub is not None else "sSup")
        wrap = _m(tag)
        _sub(wrap, "e").append(el)
        if sub is not None:
            _sub(wrap, "sub").extend(sub)
        if sup is not None:
            _sub(wrap, "sup").extend(sup)
        return wrap

    def _nary(self, chr_: str) -> etree._Element:
        sub, sup = self._limits()
        nary = _m("nary")
        pr = _sub(nary, "naryPr")
        _sub(pr, "chr", val=chr_)
        _sub(pr, "limLoc", val="undOvr")
        if sub is None:
            _sub(pr, "subHide", val="1")
        if sup is None:
            _sub(pr, "supHide", val="1")
        _sub(nary, "sub").extend(sub or [])
        _sub(nary, "sup").extend(sup or [])
        _sub(nary, "e").extend(self.seq(nary_body=True))
        return nary


def latex_to_omath(src: str) -> etree._Element:
    parser = _LatexParser(src)
    omath = _m("oMath")
    omath.extend(parser.seq())
    if parser.peek() is not None:
        raise ValueError(f"Unparsed LaTeX near token {parser.peek()!r} in {src!r}")
    return omath


# --------------------------------------------------------------------------------------------
# Labels, cross-references and citations
# --------------------------------------------------------------------------------------------
LABEL_DEF = re.compile(r"\{#(fig|tbl|eq):([A-Za-z0-9_-]+)\}")
LABEL_REF = re.compile(r"\{(fig|tbl|eq):([A-Za-z0-9_-]+)\}")
CITE = re.compile(r"\[(@[A-Za-z0-9_-]+(?:;\s*@[A-Za-z0-9_-]+)*)\]")


class Refs:
    """Numbers figures, tables, equations and citations in document order."""

    def __init__(self, text: str, bib: dict[str, str]):
        self.num: dict[tuple[str, str], int] = {}
        counters = {"fig": 0, "tbl": 0, "eq": 0}
        for kind, key in LABEL_DEF.findall(text):
            if (kind, key) in self.num:
                raise ValueError(f"duplicate label {kind}:{key}")
            counters[kind] += 1
            self.num[(kind, key)] = counters[kind]
        self.cite_order: list[str] = []
        for group in CITE.findall(text):
            for key in re.findall(r"@([A-Za-z0-9_-]+)", group):
                if key not in bib:
                    raise ValueError(f"citation @{key} is not in references.md")
                if key not in self.cite_order:
                    self.cite_order.append(key)
        unused = sorted(set(bib) - set(self.cite_order))
        if unused:
            raise ValueError(f"references never cited: {unused}")
        for kind, key in LABEL_REF.findall(text):
            if (kind, key) not in self.num:
                raise ValueError(f"reference to undefined label {kind}:{key}")
        self.bib = bib

    def resolve(self, line: str) -> str:
        names = {"fig": "Figure", "tbl": "Table"}

        def ref(m: re.Match) -> str:
            n = self.num[(m.group(1), m.group(2))]
            return f"({n})" if m.group(1) == "eq" else f"{names[m.group(1)]} {n}"

        def cite(m: re.Match) -> str:
            nums = sorted(self.cite_order.index(k) + 1 for k in re.findall(r"@([A-Za-z0-9_-]+)", m.group(1)))
            return ", ".join(f"[{n}]" for n in nums)

        return CITE.sub(cite, LABEL_REF.sub(ref, line))


def load_bib() -> dict[str, str]:
    bib = {}
    for line in BIB_FILE.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            key, text = line.split(": ", 1)
            bib[key.strip()] = text.strip()
    return bib


# --------------------------------------------------------------------------------------------
# Inline Markdown -> runs
# --------------------------------------------------------------------------------------------
INLINE = re.compile(r"(`[^`]+`|\$[^$]+\$|\*\*|\*)")


def add_inline(par, text: str, size: float | None = None, bold: bool = False) -> None:
    state = {"b": bold, "i": False}
    for part in INLINE.split(text):
        if not part:
            continue
        if part == "**":
            state["b"] = not state["b"]
            continue
        if part == "*":
            state["i"] = not state["i"]
            continue
        if part.startswith("$") and part.endswith("$") and len(part) > 2:
            par._p.append(latex_to_omath(part[1:-1]))
            continue
        code = part.startswith("`") and part.endswith("`") and len(part) > 2
        run = par.add_run(part[1:-1] if code else part)
        run.bold = state["b"]
        run.italic = state["i"]
        if code:
            run.font.name = CODE_FONT
            run._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), CODE_FONT)
            run.font.size = Pt((size or 11) - 1.5)
            run.font.color.rgb = RGBColor(0x26, 0x32, 0x3F)
        elif size:
            run.font.size = Pt(size)


# --------------------------------------------------------------------------------------------
# Document helpers
# --------------------------------------------------------------------------------------------
def add_field(par, instr: str, placeholder: str = "") -> None:
    def fld(kind: str):
        r = OxmlElement("w:r")
        f = OxmlElement("w:fldChar")
        f.set(qn("w:fldCharType"), kind)
        r.append(f)
        return r

    par._p.append(fld("begin"))
    r = OxmlElement("w:r")
    t = OxmlElement("w:instrText")
    t.set(qn("xml:space"), "preserve")
    t.text = f" {instr} "
    r.append(t)
    par._p.append(r)
    par._p.append(fld("separate"))
    if placeholder:
        par.add_run(placeholder)
    par._p.append(fld("end"))


def shade(cell, hex_fill: str) -> None:
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcpr.append(shd)


def repeat_header(row) -> None:
    trpr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trpr.append(el)
    cant = OxmlElement("w:cantSplit")
    trpr.append(cant)


def keep_with_next(par) -> None:
    par.paragraph_format.keep_with_next = True


def setup_styles(doc: Document) -> None:
    st = doc.styles
    normal = st["Normal"]
    normal.font.name = BODY_FONT
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.font.size = Pt(12)
    pf = normal.paragraph_format
    pf.space_after = Pt(6)
    pf.line_spacing = 1.3
    for name, size, before in (("Heading 1", 15, 18), ("Heading 2", 12.5, 12), ("Title", 26, 0)):
        s = st[name]
        s.font.name = BODY_FONT
        s.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
        rfonts = s.element.rPr.rFonts
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rfonts.get(qn(a)) is not None:
                del rfonts.attrib[qn(a)]
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = ACCENT
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(6)
        s.paragraph_format.keep_with_next = True
    for level in (1, 2):
        name = f"toc {level}"
        try:
            toc_style = st[name]
        except KeyError:
            toc_style = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            toc_style.base_style = st["Normal"]
        toc_style.paragraph_format.line_spacing = 1.0
        toc_style.paragraph_format.space_after = Pt(3)
        toc_style.paragraph_format.left_indent = Cm(0.6 * (level - 1))
    cap = st["Caption"]
    cap.font.name = BODY_FONT
    cap.font.size = Pt(9.5)
    cap.font.italic = False
    cap.font.bold = False
    cap.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    cap.paragraph_format.space_after = Pt(10)


def add_caption(doc: Document, label: str, number: int, text: str, before_object: bool) -> None:
    par = doc.add_paragraph(style="Caption")
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if label == "Figure" else WD_ALIGN_PARAGRAPH.LEFT
    r = par.add_run(f"{label} ")
    r.bold = True
    add_field(par, f"SEQ {label} \\* ARABIC", str(number))
    for run in par.runs[1:]:
        run.bold = True
    rb = par.add_run(". ")
    rb.bold = True
    add_inline(par, text, size=9.5)
    if before_object:
        keep_with_next(par)
        par.paragraph_format.space_after = Pt(3)


def add_figure(doc: Document, rel_path: str, caption: str, number: int) -> None:
    path = FINAL / rel_path
    w, h = Image.open(path).size
    width = TEXT_WIDTH_CM
    if width * h / w > MAX_FIG_HEIGHT_CM:
        width = MAX_FIG_HEIGHT_CM * w / h
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    keep_with_next(par)
    par.add_run().add_picture(str(path), width=Cm(width))
    add_caption(doc, "Figure", number, caption, before_object=False)


def parse_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def add_table(doc: Document, lines: list[str], number: int | None, title: str = "",
              font_size: float | None = None) -> None:
    header = parse_row(lines[0])
    aligns = []
    for spec in parse_row(lines[1]):
        if spec.startswith(":") and spec.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif spec.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
    body = [parse_row(line) for line in lines[2:]]
    ncols = len(header)
    size = font_size or (9.5 if ncols <= 5 else 8.5 if ncols <= 7 else 7.5)
    if number is not None:
        add_caption(doc, "Table", number, title, before_object=True)
    table = doc.add_table(rows=1 + len(body), cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, row in enumerate([header] + body):
        for c_idx in range(ncols):
            text = row[c_idx] if c_idx < len(row) else ""
            cell = table.rows[r_idx].cells[c_idx]
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.0
            par.alignment = aligns[c_idx] if r_idx else WD_ALIGN_PARAGRAPH.LEFT
            add_inline(par, text, size=size, bold=(r_idx == 0))
            if r_idx == 0:
                shade(cell, "DCE4EE")
    # Column widths: each column gets room for its longest word, the rest is shared by content length.
    plain = lambda t: re.sub(r"[`*$]", "", t)
    char_cm = 0.205 * size / 9.5
    mins, weights = [], []
    for c in range(ncols):
        col = [plain(r[c]) if c < len(r) else "" for r in body]
        words = [w for x in col + [plain(header[c])] for w in x.split()]
        # +0.55 cm covers the default left/right cell margins and bold text.
        mins.append(min(max((len(w) for w in words), default=3), 16) * char_cm * 1.1 + 0.55)
        weights.append(max(sum(len(x) for x in col) / max(len(col), 1), 1.0))
    target = TEXT_WIDTH_CM * 0.85
    if sum(mins) > target:  # wide tables: cap the widest minimums first, so short words never break
        lo, hi = 0.0, max(mins)
        for _ in range(40):
            cap = (lo + hi) / 2
            lo, hi = (cap, hi) if sum(min(m, cap) for m in mins) < target else (lo, cap)
        mins = [min(m, lo) for m in mins]
    spare = max(TEXT_WIDTH_CM - sum(mins), 0.0)
    total = sum(weights)
    table.autofit = False
    for c in range(ncols):
        width = Cm(mins[c] + spare * weights[c] / total)
        table.columns[c].width = width
        for row in table.rows:
            row.cells[c].width = width
    repeat_header(table.rows[0])
    for r_idx, row in enumerate(table.rows):
        if r_idx > 0:
            trpr = row._tr.get_or_add_trPr()
            trpr.append(OxmlElement("w:cantSplit"))
        if r_idx < len(table.rows) - 1:
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.keep_with_next = True
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def _no_borders(table) -> None:
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblpr.append(borders)


def add_display_math(doc: Document, latex: str, number: int | None = None) -> None:
    """Centered equation; with a number, a borderless 3-column row puts "(n)" at the right margin."""
    if number is None:
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para = _m("oMathPara")
        para.append(latex_to_omath(latex))
        par._p.append(para)
        return
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _no_borders(table)
    for c, w in enumerate((1.6, TEXT_WIDTH_CM - 3.2, 1.6)):
        table.columns[c].width = Cm(w)
        table.rows[0].cells[c].width = Cm(w)
    trpr = table.rows[0]._tr.get_or_add_trPr()
    trpr.append(OxmlElement("w:cantSplit"))
    mid = table.rows[0].cells[1].paragraphs[0]
    mid.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para = _m("oMathPara")
    para.append(latex_to_omath(latex))
    mid._p.append(para)
    right = table.rows[0].cells[2].paragraphs[0]
    right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    right.add_run(f"({number})")
    for cell in table.rows[0].cells:
        for p in cell.paragraphs:
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(2)
        tcpr = cell._tc.get_or_add_tcPr()
        va = OxmlElement("w:vAlign")
        va.set(qn("w:val"), "center")
        tcpr.append(va)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 0.8


def add_list_item(doc: Document, marker: str, text: str) -> None:
    par = doc.add_paragraph()
    fmt = par.paragraph_format
    fmt.left_indent = Cm(0.9)
    fmt.first_line_indent = Cm(-0.6)
    fmt.space_after = Pt(3)
    fmt.tab_stops.add_tab_stop(Cm(0.9))
    par.add_run(f"{marker}\t")
    add_inline(par, text)
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


# --------------------------------------------------------------------------------------------
# Document assembly
# --------------------------------------------------------------------------------------------
TEAM = [
    ("Osman Buğra Örten", "220504012"),
    ("Nisa Bozkurt", "220504014"),
    ("Melisa Abdelrahman", "220502004"),
    ("Begüm Sude Bölükbaş", "220504042"),
    ("Berra Günnur Bora", "230505004"),
]
INSTRUCTOR = "Dr. Naim Mahmood Musleh Ajlouni"


def _centered(doc: Document, text: str, size: float, bold: bool = False, color=None, after: float = 4,
              before: float = 0, italic: bool = False) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    r.font.size, r.bold, r.italic = Pt(size), bold, italic
    if color is not None:
        r.font.color.rgb = color


COVER_INFO = [
    "| Field | Entry |",
    "| --- | --- |",
    "| Project title | ARDDS — AI-Assisted Rare Disease Decision Support: phenotype-based ranking of rare diseases with explained evidence |",
    "| Team number / name | Team 03 — ARDDS |",
    "| Product type | Software-only |",
    f"| Supervisor | {INSTRUCTOR} |",
    "| Course code and term | Interdisciplinary Design Project, Fall 2026 |",
    "| Submission date | 13 December 2026 (Week 13) |",
    "| Repository link | https://github.com/BegumSude/ARDDS-project |",
]
MEMBERS = [
    "| Team member (full name) | Student ID | Discipline | Main responsibility in the project |",
    "| --- | --- | --- | --- |",
    "| Osman Buğra Örten | 220504012 | CE (Software Engineering) | Ranking engine, explanation and re-ranking (F4, F5, F7); offline evaluation (F9) |",
    "| Nisa Bozkurt | 220504014 | CE (Software Engineering) | Data loading and versioning (F1); gene information (F6); offline evaluation (F9) |",
    "| Melisa Abdelrahman | 220502004 | IE (Industrial Engineering) | Requirements, decision matrix, human factors; display safeguards (F8); evaluation design |",
    "| Begüm Sude Bölükbaş | 220504042 | CE + IE (double major) | Coordination and integration; term search, profile and result display (F2, F3, F8); user interface and optional assistant |",
    "| Berra Günnur Bora | 230505004 | BME (Molecular Biology and Genetics) | Clinical and biomedical validation; HPO interpretation; gene information (F6); safety review |",
]


def cover(doc: Document) -> None:
    _centered(doc, "Electrical Engineering   ·   Computer Engineering   ·   Biomedical Engineering", 10,
              color=RGBColor(0x55, 0x55, 0x55), before=6, after=10)
    _centered(doc, "Interdisciplinary Design Project", 13, bold=True, after=2)
    _centered(doc, "Final Project Technical Report", 12, after=26)
    _centered(doc, "ARDDS", 36, bold=True, color=ACCENT, after=4)
    _centered(doc, "AI-Assisted Rare Disease Decision Support", 17, color=ACCENT, after=24)
    add_table(doc, COVER_INFO, None, font_size=10)
    add_table(doc, MEMBERS, None, font_size=9.5)
    _centered(doc, "Not a diagnosis · Research use only", 10, italic=True, color=RGBColor(0x66, 0x66, 0x66),
              before=10)


def front_title(doc: Document, text: str, before: float = 0) -> None:
    """Unnumbered front-matter title (kept out of the table of contents)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold, r.font.size, r.font.color.rgb = True, Pt(15), ACCENT


def toc(doc: Document) -> None:
    front_title(doc, "Table of Contents")
    add_field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u', "Update the field to build the table of contents.")
    doc.add_page_break()
    for title, label in (("List of Figures", "Figure"), ("List of Tables", "Table")):
        front_title(doc, title, before=0 if label == "Figure" else 20)
        add_field(doc.add_paragraph(), f'TOC \\h \\z \\c "{label}"', "Update the field to build this list.")


def header_footer(doc: Document) -> None:
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run("ARDDS · Final Report · Team 03")
    r.font.size, r.font.color.rgb = Pt(9), RGBColor(0x66, 0x66, 0x66)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(fp, "PAGE", "1")
    for run in fp.runs:
        run.font.size = Pt(9)


def read_sources() -> str:
    return "\n".join((FINAL / n).read_text(encoding="utf-8") for n in SOURCES)


def body(doc: Document, refs: Refs) -> dict[str, int]:
    counts = {"table": 0, "figure": 0, "equation": 0}
    lines = read_sources().splitlines()
    pending_caption: tuple[int, str] | None = None
    i = 0
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s or s == "---" or s.startswith("# "):
            i += 1
            continue
        if s == "<!-- PAGEBREAK -->":
            doc.add_page_break()
        elif s == "<!-- TOC -->":
            toc(doc)
        elif s == "<!-- REFERENCES -->":
            for n, key in enumerate(refs.cite_order, 1):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(1.0)
                p.paragraph_format.first_line_indent = Cm(-1.0)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.tab_stops.add_tab_stop(Cm(1.0))
                add_inline(p, f"[{n}]\t{refs.bib[key]}", size=10.5)
        elif s.startswith("#### "):
            front_title(doc, s[5:])
        elif s.startswith("## "):
            heading = doc.add_heading(s[3:], level=1)
            # New page for the first section and the back matter; other sections follow on.
            heading.paragraph_format.page_break_before = s[3:].startswith("1 ") or s[3:] in ("References", "Appendices")
        elif s.startswith("### "):
            doc.add_heading(s[4:], level=2)
        elif s.startswith("Table: "):
            m = LABEL_DEF.search(s)
            assert m and m.group(1) == "tbl", f"table caption without label: {s}"
            pending_caption = (refs.num[("tbl", m.group(2))], refs.resolve(LABEL_DEF.sub("", s[7:]).strip()))
        elif s.startswith("$$"):
            m = LABEL_DEF.search(s)
            latex = LABEL_DEF.sub("", s).strip()
            latex = latex[2:-2].strip()
            if doc.paragraphs:
                doc.paragraphs[-1].paragraph_format.keep_with_next = True  # formula stays with its lead-in
            add_display_math(doc, latex, refs.num[("eq", m.group(2))] if m else None)
            counts["equation"] += 1
        elif m := re.match(r"!\[(.*)\]\((.+?)\)(\{#fig:[A-Za-z0-9_-]+\})?$", s):
            counts["figure"] += 1
            key = LABEL_DEF.search(m.group(3) or "")
            num = refs.num[("fig", key.group(2))] if key else counts["figure"]
            assert num == counts["figure"], f"figure order mismatch at {s[:40]}"
            add_figure(doc, m.group(2), refs.resolve(m.group(1)), num)
        elif s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(refs.resolve(lines[i]))
                i += 1
            if pending_caption:
                counts["table"] += 1
                assert pending_caption[0] == counts["table"], "table order mismatch"
                add_table(doc, block, pending_caption[0], pending_caption[1])
            else:
                add_table(doc, block, None)
            pending_caption = None
            continue
        elif m := re.match(r"(\d+)\.\s+(.*)", s):
            add_list_item(doc, f"{m.group(1)}.", refs.resolve(m.group(2)))
        elif s.startswith("- "):
            add_list_item(doc, "•", refs.resolve(s[2:]))
        else:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(p, refs.resolve(s))
        i += 1
    return counts


def build_docx() -> dict[str, int]:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.5))
    sec.top_margin = sec.bottom_margin = Cm(2.3)
    setup_styles(doc)
    doc.core_properties.title = "ARDDS — AI-Assisted Rare Disease Decision Support: Final Report"
    doc.core_properties.author = "Team 03"
    refs = Refs(read_sources(), load_bib())
    cover(doc)
    header_footer(doc)
    counts = body(doc, refs)
    doc.save(OUT_DOCX)
    return counts


APPLESCRIPT = r'''
on run argv
    set docxPath to item 1 of argv
    set pdfPath to item 2 of argv
    tell application "Microsoft Word"
        activate
        delay 2
        open (POSIX file docxPath)
        delay 1
        set d to active document
        repeat with i from 1 to (count of tables of contents of d)
            update (table of contents i of d)
            set pf to paragraph format of (text object of table of contents i of d)
            set line spacing rule of pf to line space single
            set space before of pf to 0
            set space after of pf to 2
        end repeat
        repeat with i from 1 to (count of tables of figures of d)
            update (table of figures i of d)
        end repeat
        save d
        save as d file name pdfPath file format format PDF
        close d saving no
    end tell
end run
'''


def build_pdf() -> None:
    """Open the docx in Microsoft Word, refresh the TOC, save, and export PDF."""
    res = subprocess.run(
        ["osascript", "-e", APPLESCRIPT, str(OUT_DOCX), str(OUT_PDF)],
        capture_output=True, text=True, timeout=300,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Word export failed: {res.stderr.strip()}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true", help="build the .docx only")
    args = ap.parse_args()
    counts = build_docx()
    print(f"docx: {OUT_DOCX.relative_to(ROOT)} | tables {counts['table']} | figures {counts['figure']} "
          f"| display equations {counts['equation']}")
    text = read_sources()
    placeholders = re.findall(r"TODO|TBD|lorem|AUTHORS —|\[insert|\[bracket", text)
    print(f"placeholders remaining: {len(placeholders)}")
    if not args.no_pdf:
        build_pdf()
        print(f"pdf:  {OUT_PDF.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
