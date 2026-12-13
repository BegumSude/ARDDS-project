"""Phenopacket Store case loader, leakage flagging, and PMID-grouped dev/test split (U9)."""

from __future__ import annotations

import json
import pickle
import random
import re
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ardds.annotations import Annotations
from ardds.ontology import Ontology
from ardds.profile import Profile

_PMID_FILE_RE = re.compile(r"PMID[_:](\d+)", re.IGNORECASE)
_PMID_ID_RE = re.compile(r"PMID:\s*(\d+)", re.IGNORECASE)
NEURO_GROUP_ID = "HP:0000707"


@dataclass(frozen=True, slots=True)
class Case:
    """Single evaluable Phenopacket case with leakage and organ-system metadata."""

    id: str
    pmid: str | None
    observed: tuple[str, ...]
    excluded: tuple[str, ...]
    disease: str
    group: str | None
    leak: str  # "overlapping" | "disjoint"

    def to_profile(self, onto: Ontology | None = None) -> Profile:
        """Convert to a label-free Profile for the ranking engine (R9)."""
        return Profile(
            observed=self.observed,
            excluded=self.excluded,
            unknown=(),
            onto=onto,
        )


def _extract_pmids(doc: dict[str, Any], filename: str) -> list[str]:
    pmids: list[str] = []
    meta = doc.get("metaData") or {}
    for ref in meta.get("externalReferences") or ():
        ref_id = str(ref.get("id") or "")
        m = _PMID_ID_RE.search(ref_id)
        if m:
            norm = f"PMID:{m.group(1)}"
            if norm not in pmids:
                pmids.append(norm)
    if not pmids:
        m_file = _PMID_FILE_RE.search(filename)
        if m_file:
            pmids.append(f"PMID:{m_file.group(1)}")
    return pmids


def load_cases(
    cases_dir: str | Path,
    onto: Ontology,
    ann: Annotations,
    return_audit: bool = False,
) -> list[Case] | tuple[list[Case], dict[str, Any]]:
    """Load all evaluable Phenopacket JSON cases from cases_dir (*/*.json)."""
    root = Path(cases_dir)
    json_files = sorted(root.glob("*/*.json"))

    cases: list[Case] = []
    excluded_reasons: Counter[str] = Counter()
    total_files = len(json_files)
    seen_ids: set[str] = set()

    for fpath in json_files:
        try:
            with fpath.open("r", encoding="utf-8") as f:
                doc = json.load(f)
        except Exception:
            excluded_reasons["invalid_json"] += 1
            continue

        # Disease extraction
        diseases = doc.get("diseases") or []
        omim_ids: list[str] = []
        for d in diseases:
            tid = str((d.get("term") or {}).get("id") or "").strip()
            if tid.startswith("OMIM:"):
                omim_ids.append(tid)

        if not omim_ids:
            excluded_reasons["no_omim_disease"] += 1
            continue

        matched_dis = next((d for d in omim_ids if d in ann.profiles), None)
        if matched_dis is None:
            excluded_reasons["disease_not_in_hpoa"] += 1
            continue

        # Phenotype extraction
        obs_set: set[str] = set()
        exc_set: set[str] = set()
        for feat in doc.get("phenotypicFeatures") or ():
            tid = str((feat.get("type") or {}).get("id") or "").strip()
            if not tid:
                continue
            cid = onto.canon(tid)
            if feat.get("excluded"):
                exc_set.add(cid)
            else:
                obs_set.add(cid)

        # Ensure observed takes precedence if same canonical term appears twice
        exc_set.difference_update(obs_set)

        if not obs_set:
            excluded_reasons["no_observed_phenotypes"] += 1
            continue

        pmids = _extract_pmids(doc, fpath.name)
        primary_pmid = pmids[0] if pmids else None

        dis_refs = ann.refs.get(matched_dis, set())
        is_overlap = any(p in dis_refs for p in pmids)
        leak = "overlapping" if is_overlap else "disjoint"

        raw_id = str(doc.get("id") or fpath.stem).strip()
        # Ensure unique case ID across gene folders
        case_id = raw_id if raw_id not in seen_ids else f"{fpath.parent.name}/{fpath.stem}"
        seen_ids.add(case_id)

        cases.append(
            Case(
                id=case_id,
                pmid=primary_pmid,
                observed=tuple(sorted(obs_set)),
                excluded=tuple(sorted(exc_set)),
                disease=matched_dis,
                group=ann.group(matched_dis),
                leak=leak,
            )
        )

    if not return_audit:
        return cases

    leak_counts = Counter(c.leak for c in cases)
    neuro_disjoint = sum(
        1 for c in cases if c.leak == "disjoint" and c.group == NEURO_GROUP_ID
    )
    audit = {
        "total_json_files": total_files,
        "evaluable_cases": len(cases),
        "excluded_total": sum(excluded_reasons.values()),
        "excluded_reasons": dict(sorted(excluded_reasons.items())),
        "overlapping": leak_counts["overlapping"],
        "disjoint": leak_counts["disjoint"],
        "neuro_disjoint": neuro_disjoint,
    }
    return cases, audit


def make_split(
    cases: list[Case],
    seed: int = 42,
    test_frac: float = 0.3,
) -> dict[str, Any]:
    """Create a deterministic PMID-grouped dev/test split with zero PMID overlap."""
    pmid_to_cases: dict[str, list[str]] = defaultdict(list)
    for c in cases:
        key = c.pmid if c.pmid is not None else f"__NO_PMID__:{c.id}"
        pmid_to_cases[key].append(c.id)

    all_keys = sorted(pmid_to_cases.keys())
    rng = random.Random(seed)
    rng.shuffle(all_keys)

    n_test = int(round(len(all_keys) * test_frac))
    test_keys = set(all_keys[:n_test])
    dev_keys = set(all_keys[n_test:])

    dev_case_ids: list[str] = []
    test_case_ids: list[str] = []
    case_to_split: dict[str, str] = {}

    for c in cases:
        key = c.pmid if c.pmid is not None else f"__NO_PMID__:{c.id}"
        if key in test_keys:
            test_case_ids.append(c.id)
            case_to_split[c.id] = "test"
        else:
            dev_case_ids.append(c.id)
            case_to_split[c.id] = "dev"

    return {
        "seed": seed,
        "test_frac": test_frac,
        "n_dev_cases": len(dev_case_ids),
        "n_test_cases": len(test_case_ids),
        "n_dev_pmids": len(dev_keys),
        "n_test_pmids": len(test_keys),
        "dev_pmids": sorted(dev_keys),
        "test_pmids": sorted(test_keys),
        "case_to_split": case_to_split,
    }


def save_cases_cache(cases: list[Case], cache_path: Path) -> None:
    """Save parsed cases list to a local pickle cache for faster repeated eval runs."""
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=cache_path.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        try:
            pickle.dump(cases, tmp, protocol=pickle.HIGHEST_PROTOCOL)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise
    tmp_path.replace(cache_path)


def load_cases_cached(
    cases_dir: str | Path,
    onto: Ontology,
    ann: Annotations,
    cache_path: Path | None = None,
) -> list[Case]:
    """Load cases using pickle cache if present."""
    if cache_path is not None and cache_path.exists():
        try:
            with cache_path.open("rb") as f:
                data = pickle.load(f)
            if isinstance(data, list) and data and isinstance(data[0], Case):
                return data
        except Exception:
            pass
    cases = load_cases(cases_dir, onto, ann, return_audit=False)
    assert isinstance(cases, list)
    if cache_path is not None:
        save_cases_cache(cases, cache_path)
    return cases
