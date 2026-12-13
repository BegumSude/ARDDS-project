#!/usr/bin/env python3
"""Check that the numbers in the final report text come from result files (M5-08).

Every decimal or percentage in reports/final/t*.md is looked up among the numeric values of
reports/*.json, written the ways the report writes them (2-decimal percentages of fractions,
rounded milliseconds, 4-decimal MRR, ...). Numbers that are not found are listed for manual
review; many of them are legitimately derived (differences, ratios) or come from code or data
files rather than from a JSON result.

Usage:
    .venv/bin/python scripts/check_numbers.py
"""

from __future__ import annotations

import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = [ROOT / "reports" / "final" / n for n in ("t0_front.md", "t1_4.md", "t5_6.md", "t7_8.md", "t9_11.md", "t_appendix.md")]
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+\.\d+)(%?)")


def _round(value: float, places: int) -> str:
    q = Decimal(1).scaleb(-places)
    return str(Decimal(repr(value)).quantize(q, rounding=ROUND_HALF_UP))


def _leaves(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from _leaves(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _leaves(v)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        yield obj


def known_values() -> set[str]:
    known: set[str] = set()
    for path in sorted((ROOT / "reports").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for v in _leaves(data):
            if isinstance(v, int):
                known.add(f"{v:,}")
                known.add(str(v))
                continue
            for places in (1, 2, 3, 4):
                known.add(_round(v, places))
            if 0.0 <= v <= 1.0:  # fractions reported as percentages
                for places in (1, 2):
                    known.add(_round(v * 100, places))
    return known


def main() -> int:
    known = known_values()
    missing: dict[str, set[str]] = {}
    total = 0
    for src in SOURCES:
        for line in src.read_text(encoding="utf-8").splitlines():
            for raw, _pct in NUM.findall(line):
                total += 1
                if raw not in known and raw.replace(",", "") not in known:
                    missing.setdefault(raw, set()).add(src.name)
    print(f"numbers checked: {total} | distinct not found in reports/*.json: {len(missing)}")
    for raw in sorted(missing, key=lambda x: float(x.replace(",", ""))):
        print(f"  {raw:>12}  ({', '.join(sorted(missing[raw]))})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
