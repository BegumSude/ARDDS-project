#!/usr/bin/env python3
"""Verify that no case ID or PMID in docs/usability_cases.md belongs to the locked test split (M4-02)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_DOC = ROOT / "docs" / "usability_cases.md"
SPLIT_PATH = ROOT / "data" / "split.json"


def main() -> int:
    text = CASES_DOC.read_text(encoding="utf-8")
    split = json.loads(SPLIT_PATH.read_text(encoding="utf-8"))
    case_to_split = split["case_to_split"]
    test_pmids = set(split["test_pmids"])

    case_ids = sorted(set(re.findall(r"`(PMID_[0-9A-Za-z_]+)`", text)))
    pmids = sorted(set(re.findall(r"`(PMID:\d+)`", text)))

    assert case_ids, "No case IDs found in docs/usability_cases.md"
    assert pmids, "No PMIDs found in docs/usability_cases.md"

    violations: list[str] = []
    for cid in case_ids:
        sp = case_to_split.get(cid)
        if sp != "dev":
            violations.append(f"Case {cid} split={sp!r} (expected 'dev')")

    for pmid in pmids:
        if pmid in test_pmids:
            violations.append(f"PMID {pmid} appears in test_pmids")

    if violations:
        print("FAIL:", violations)
        return 1

    print(
        f"PASS: {len(case_ids)} scenario cases ({', '.join(case_ids)}) and "
        f"{len(pmids)} PMIDs ({', '.join(pmids)}) are strictly in dev split (0 in test)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
