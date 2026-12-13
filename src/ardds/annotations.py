"""HPOA annotation loader, frequency parser, IC calculator, and disease grouping (U2)."""

from __future__ import annotations

import hashlib
import math
import pickle
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from ardds.ontology import Ontology

CACHE_SCHEMA_VERSION = 1

HPO_FREQ_MAP: dict[str, float] = {
    "HP:0040280": 1.0,    # Obligate (100%)
    "HP:0040281": 0.895,  # Very frequent (80-99%)
    "HP:0040282": 0.545,  # Frequent (30-79%)
    "HP:0040283": 0.17,   # Occasional (5-29%)
    "HP:0040284": 0.025,  # Very rare (1-4%)
    "HP:0040285": 0.0,    # Excluded (0%)
}

DEFAULT_FREQ = 0.5
_FRAC_RE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")
_PCT_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*%\s*$")


def parse_frequency(raw: str | None) -> tuple[float, bool]:
    """Parse an HPOA frequency field into (float_in_0_1, resolved_flag).

    Empty or unparseable values fall back to 0.5 with resolved=False.
    """
    if raw is None:
        return DEFAULT_FREQ, False
    s = raw.strip()
    if not s:
        return DEFAULT_FREQ, False

    if s in HPO_FREQ_MAP:
        return HPO_FREQ_MAP[s], True

    m_frac = _FRAC_RE.match(s)
    if m_frac:
        num = int(m_frac.group(1))
        den = int(m_frac.group(2))
        if den > 0 and 0 <= num <= den:
            return num / den, True
        return DEFAULT_FREQ, False

    m_pct = _PCT_RE.match(s)
    if m_pct:
        val = float(m_pct.group(1)) / 100.0
        if 0.0 <= val <= 1.0:
            return val, True
        return DEFAULT_FREQ, False

    return DEFAULT_FREQ, False


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class Annotations:
    """OMIM disease phenotype annotations, IC weights, references, and organ-system groups."""

    def __init__(
        self,
        profiles: dict[str, dict[str, dict[str, Any]]],
        negated: dict[str, set[str]],
        names: dict[str, str],
        refs: dict[str, set[str]],
        ic: dict[str, float],
        groups: dict[str, str | None],
        unresolved_freq_count: int = 0,
        total_pos_rows: int = 0,
    ) -> None:
        self.profiles = profiles
        self.negated = negated
        self.names = names
        self.refs = refs
        self.ic = ic
        self._groups = groups
        self.N: int = len(profiles)
        self.unresolved_freq_count = unresolved_freq_count
        self.total_pos_rows = total_pos_rows

    def group(self, dis: str) -> str | None:
        """Return the most frequent top-level organ system HPO ID for a disease."""
        return self._groups.get(dis)


def load_hpoa(
    path: str | Path,
    onto: Ontology,
    use_cache: bool = True,
    cache_path: str | Path | None = None,
) -> Annotations:
    """Load OMIM annotations from phenotype.hpoa, compute propagated IC and groups."""
    hpoa_path = Path(path)
    hpoa_hash = _sha256_file(hpoa_path)

    resolved_cache = (
        Path(cache_path)
        if cache_path is not None
        else hpoa_path.parent / "cache" / "ann.pkl"
    )

    if use_cache and resolved_cache.exists():
        try:
            with resolved_cache.open("rb") as f:
                payload = pickle.load(f)
            if (
                isinstance(payload, dict)
                and payload.get("schema") == CACHE_SCHEMA_VERSION
                and payload.get("hpoa_sha256") == hpoa_hash
                and isinstance(payload.get("annotations"), Annotations)
            ):
                return payload["annotations"]
        except Exception:
            pass

    names: dict[str, str] = {}
    refs: dict[str, set[str]] = defaultdict(set)
    negated: dict[str, set[str]] = defaultdict(set)

    # Track resolved frequencies and onset per (dis, term)
    resolved_freqs: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    onsets: dict[str, dict[str, str | None]] = defaultdict(dict)
    pos_terms: dict[str, set[str]] = defaultdict(set)

    unresolved_freq_count = 0
    total_pos_rows = 0

    with hpoa_path.open("r", encoding="utf-8") as f:
        header: list[str] | None = None
        for line in f:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\r\n").split("\t")
            if header is None:
                header = parts
                col = {name: i for i, name in enumerate(header)}
                idx_db = col["database_id"]
                idx_name = col["disease_name"]
                idx_qual = col["qualifier"]
                idx_hpo = col["hpo_id"]
                idx_ref = col["reference"]
                idx_onset = col["onset"]
                idx_freq = col["frequency"]
                idx_aspect = col["aspect"]
                continue

            if len(parts) <= idx_aspect:
                continue

            dis = parts[idx_db].strip()
            if not dis.startswith("OMIM:"):
                continue

            dname = parts[idx_name].strip()
            if dname and dis not in names:
                names[dis] = dname

            ref_field = parts[idx_ref].strip()
            if ref_field:
                for token in ref_field.split(";"):
                    tok = token.strip()
                    if tok.startswith("PMID:"):
                        refs[dis].add(tok)

            aspect = parts[idx_aspect].strip()
            if aspect != "P":
                continue

            term = onto.canon(parts[idx_hpo].strip())
            if not term:
                continue

            qualifier = parts[idx_qual].strip().upper()
            if qualifier == "NOT":
                negated[dis].add(term)
                continue

            total_pos_rows += 1
            pos_terms[dis].add(term)

            freq_val, resolved = parse_frequency(parts[idx_freq])
            if resolved:
                resolved_freqs[dis][term].append(freq_val)
            else:
                unresolved_freq_count += 1

            onset_val = parts[idx_onset].strip() or None
            if onset_val is not None and onsets[dis].get(term) is None:
                onsets[dis][term] = onset_val

    profiles: dict[str, dict[str, dict[str, Any]]] = {}
    for dis, terms in pos_terms.items():
        prof: dict[str, dict[str, Any]] = {}
        for term in terms:
            fvals = resolved_freqs[dis].get(term)
            freq = (sum(fvals) / len(fvals)) if fvals else DEFAULT_FREQ
            prof[term] = {
                "freq": freq,
                "onset": onsets[dis].get(term),
            }
        profiles[dis] = prof

    # Ensure every disease in profiles has a negated entry (may be empty set) and refs entry
    negated_dict: dict[str, set[str]] = {dis: set(negated.get(dis, ())) for dis in profiles}
    for dis, neg_set in negated.items():
        if dis not in negated_dict:
            negated_dict[dis] = set(neg_set)
    refs_dict: dict[str, set[str]] = {dis: set(r) for dis, r in refs.items()}

    # Propagated IC: IC(t) = -ln(n(t) / N)
    n_diseases = len(profiles)
    term_counts: Counter[str] = Counter()
    groups: dict[str, str | None] = {}

    for dis, prof in profiles.items():
        dis_ancestors: set[str] = set()
        top_counts: Counter[str] = Counter()
        for term in prof:
            dis_ancestors.update(onto.ancestors(term))
            for tl in onto.top_level(term):
                top_counts[tl] += 1
        for anc in dis_ancestors:
            term_counts[anc] += 1
        if top_counts:
            # Deterministic tie-break: highest count, then smallest HPO ID
            groups[dis] = min(top_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        else:
            groups[dis] = None

    ic: dict[str, float] = {}
    if n_diseases > 0:
        for term, cnt in term_counts.items():
            ic[term] = -math.log(cnt / n_diseases)

    ann = Annotations(
        profiles=profiles,
        negated=negated_dict,
        names=names,
        refs=refs_dict,
        ic=ic,
        groups=groups,
        unresolved_freq_count=unresolved_freq_count,
        total_pos_rows=total_pos_rows,
    )

    if use_cache:
        resolved_cache.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=resolved_cache.parent, delete=False) as tmp:
            tmp_path = Path(tmp.name)
            try:
                pickle.dump(
                    {
                        "schema": CACHE_SCHEMA_VERSION,
                        "hpoa_sha256": hpoa_hash,
                        "annotations": ann,
                    },
                    tmp,
                    protocol=pickle.HIGHEST_PROTOCOL,
                )
            except Exception:
                tmp_path.unlink(missing_ok=True)
                raise
        tmp_path.replace(resolved_cache)

    return ann
