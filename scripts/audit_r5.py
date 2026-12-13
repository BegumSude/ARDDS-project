#!/usr/bin/env python3
"""Synthetic R5 explanation audit across 20 profiles (M1-06)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from ardds.annotations import load_hpoa
from ardds.evalset import load_cases_cached
from ardds.explain import explain
from ardds.ontology import load_ontology
from ardds.profile import Profile
from ardds.rank import load_config, rank

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CFG_PATH = ROOT / "config" / "ranker.json"
DEFAULT_OUT_PATH = ROOT / "reports" / "r5_audit_synthetic.json"
CASES_DIR = ROOT.parent / "0.1.27"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit R5 explanation completeness.")
    parser.add_argument(
        "--real-dev",
        type=int,
        default=0,
        help="If > 0, audit N real dev cases with >=2 observed terms instead of synthetic profiles.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_PATH,
        help="Output JSON report path.",
    )
    args = parser.parse_args()

    onto = load_ontology(DATA_DIR / "hp.obo")
    ann = load_hpoa(DATA_DIR / "phenotype.hpoa", onto, use_cache=True)
    cfg = load_config(CFG_PATH)
    versions = json.loads((DATA_DIR / "VERSIONS.json").read_text(encoding="utf-8"))

    profiles: list[Profile] = []
    mode = "synthetic"
    if args.real_dev > 0:
        mode = "real_dev"
        split = json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))
        case_to_split = split["case_to_split"]
        cases = load_cases_cached(CASES_DIR, onto, ann, DATA_DIR / "cache" / "cases.pkl")
        dev_cases = [
            c
            for c in cases
            if case_to_split.get(c.id) == "dev" and len(c.observed) >= 2
        ][: args.real_dev]
        profiles = [c.to_profile(onto=onto) for c in dev_cases]
    else:
        diseases = [d for d in sorted(ann.profiles.keys()) if len(ann.profiles[d]) >= 5][:20]
        for d in diseases:
            terms = sorted(ann.profiles[d].keys())
            profiles.append(
                Profile(
                    observed=terms[:3],
                    excluded=[terms[3]],
                    unknown=[terms[4]],
                    onto=onto,
                )
            )

    total_candidates = 0
    passed_candidates = 0

    for profile in profiles:
        res = rank(profile, ann, onto, cfg, k=5)
        for cand in res["candidates"]:
            total_candidates += 1
            exp = explain(profile, cand["disease_id"], ann, onto)
            ok = (
                set(exp.keys()) == {"matched", "conflicting", "not_recorded"}
                and isinstance(exp["matched"], list)
                and isinstance(exp["conflicting"], list)
                and isinstance(exp["not_recorded"], list)
                and len(exp["not_recorded"]) <= 10
                and all(c["term"] not in profile.unknown for c in exp["conflicting"])
            )
            if ok:
                passed_candidates += 1

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "config_sha256": _sha256_file(CFG_PATH),
        "data_versions": {
            fname: {
                "release": info.get("release"),
                "sha256": info.get("sha256"),
                "version_line": info.get("version_line"),
            }
            for fname, info in versions.get("files", {}).items()
        },
        "mode": mode,
        "n_profiles": len(profiles),
        "total_candidates": total_candidates,
        "passed_candidates": passed_candidates,
        "pass_rate": (passed_candidates / total_candidates) if total_candidates else 0.0,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"R5 {mode} audit: {passed_candidates}/{total_candidates} "
        f"({report['pass_rate'] * 100:.1f}%) -> {args.out}"
    )
    return 0 if passed_candidates == total_candidates and total_candidates > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
