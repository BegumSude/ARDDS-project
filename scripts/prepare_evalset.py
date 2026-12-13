#!/usr/bin/env python3
"""Audit Phenopacket Store 0.1.27 cases and freeze PMID-grouped dev/test split (M2-01)."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from ardds.annotations import load_hpoa
from ardds.evalset import load_cases, make_split, save_cases_cache
from ardds.ontology import load_ontology

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"
CASES_DIR = ROOT.parent / "0.1.27"


def _meta() -> dict:
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))
    return {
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
    }


def main() -> int:
    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)

    cases, audit = load_cases(CASES_DIR, onto, ann, return_audit=True)
    save_cases_cache(cases, DATA_DIR / "cache" / "cases.pkl")

    split = make_split(cases, seed=42, test_frac=0.3)
    case_to_split = split["case_to_split"]

    # Group x leak x split breakdown
    group_breakdown: dict[str, dict[str, int]] = defaultdict(lambda: Counter())
    for c in cases:
        grp = c.group or "UNKNOWN"
        grp_name = onto.terms[grp]["name"] if grp in onto.terms else grp
        key = f"{grp} ({grp_name})"
        sp = case_to_split[c.id]
        group_breakdown[key][f"{c.leak}_{sp}"] += 1
        group_breakdown[key]["total"] += 1

    meta = _meta()

    audit_report = {
        **meta,
        **audit,
        "split_summary": {
            "seed": split["seed"],
            "test_frac": split["test_frac"],
            "n_dev_cases": split["n_dev_cases"],
            "n_test_cases": split["n_test_cases"],
            "n_dev_pmids": split["n_dev_pmids"],
            "n_test_pmids": split["n_test_pmids"],
        },
        "group_leak_split": {
            k: dict(sorted(v.items()))
            for k, v in sorted(group_breakdown.items(), key=lambda kv: -kv[1]["total"])
        },
    }

    split_report = {
        **meta,
        **split,
    }

    (ROOT / "reports" / "eval_data_audit.json").write_text(
        json.dumps(audit_report, indent=2) + "\n", encoding="utf-8"
    )
    (DATA_DIR / "split.json").write_text(
        json.dumps(split_report, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / "reports" / "split.json").write_text(
        json.dumps(split_report, indent=2) + "\n", encoding="utf-8"
    )

    print(
        f"Loaded {audit['evaluable_cases']}/{audit['total_json_files']} cases "
        f"(excluded={audit['excluded_total']}: {audit['excluded_reasons']})"
    )
    print(
        f"overlapping={audit['overlapping']} disjoint={audit['disjoint']} "
        f"neuro_disjoint={audit['neuro_disjoint']}"
    )
    print(
        f"split: dev={split['n_dev_cases']} cases ({split['n_dev_pmids']} PMIDs), "
        f"test={split['n_test_cases']} cases ({split['n_test_pmids']} PMIDs)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
