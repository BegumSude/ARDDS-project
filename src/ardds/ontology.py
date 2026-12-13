"""HPO OBO ontology parser and hierarchy queries (U2)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

PHENOTYPIC_ABNORMALITY_ID = "HP:0000118"
_QUOTED_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')


def _extract_quoted(value: str) -> str | None:
    match = _QUOTED_RE.search(value)
    if not match:
        return None
    text = match.group(1)
    return text.replace(r'\"', '"').replace(r"\\", "\\")


class Ontology:
    """In-memory HPO ontology with cached ancestor and top-level lookups."""

    def __init__(
        self,
        terms: dict[str, dict[str, Any]],
        alt_to_id: dict[str, str],
        replaced_by: dict[str, str],
    ) -> None:
        self.terms = terms
        self.alt_to_id = alt_to_id
        self.replaced_by = replaced_by
        self._anc_cache: dict[str, set[str]] = {}
        self._top_cache: dict[str, set[str]] = {}
        self.top_level_terms: frozenset[str] = frozenset(
            tid
            for tid, info in terms.items()
            if not info["obsolete"] and PHENOTYPIC_ABNORMALITY_ID in info["parents"]
        )

    def canon(self, term_id: str) -> str:
        """Resolve alt_id and replaced_by chains to the canonical HPO ID."""
        cur = term_id.strip()
        seen: set[str] = set()
        while cur not in seen:
            seen.add(cur)
            if cur in self.alt_to_id:
                cur = self.alt_to_id[cur]
            elif cur in self.replaced_by:
                cur = self.replaced_by[cur]
            else:
                break
        return cur

    def ancestors(self, term_id: str) -> set[str]:
        """Return set of all ancestor HPO IDs (including the canonical term itself)."""
        cid = self.canon(term_id)
        cached = self._anc_cache.get(cid)
        if cached is not None:
            return cached
        if cid not in self.terms:
            return set()

        result: set[str] = {cid}
        stack = list(self.terms[cid]["parents"])
        while stack:
            parent = self.canon(stack.pop())
            if parent in result:
                continue
            result.add(parent)
            pinfo = self.terms.get(parent)
            if pinfo is not None:
                stack.extend(pinfo["parents"])

        self._anc_cache[cid] = result
        return result

    def top_level(self, term_id: str) -> set[str]:
        """Return set of top-level organ system ancestors (direct children of HP:0000118)."""
        cid = self.canon(term_id)
        cached = self._top_cache.get(cid)
        if cached is not None:
            return cached
        res = self.ancestors(cid).intersection(self.top_level_terms)
        self._top_cache[cid] = res
        return res


def load_ontology(path: str | Path) -> Ontology:
    """Parse an HPO OBO file without external OBO libraries."""
    obo_path = Path(path)
    terms: dict[str, dict[str, Any]] = {}
    alt_to_id: dict[str, str] = {}
    replaced_by: dict[str, str] = {}

    in_term = False
    cur_id: str | None = None
    cur_name: str = ""
    cur_def: str | None = None
    cur_synonyms: list[str] = []
    cur_parents: list[str] = []
    cur_alt_ids: list[str] = []
    cur_obsolete = False
    cur_replaced_by: str | None = None

    def flush() -> None:
        nonlocal cur_id, cur_name, cur_def, cur_synonyms, cur_parents
        nonlocal cur_alt_ids, cur_obsolete, cur_replaced_by
        if cur_id is not None:
            terms[cur_id] = {
                "name": cur_name,
                "synonyms": cur_synonyms,
                "parents": cur_parents,
                "obsolete": cur_obsolete,
                "definition": cur_def,
            }
            for alt in cur_alt_ids:
                alt_to_id[alt] = cur_id
            if cur_replaced_by is not None:
                replaced_by[cur_id] = cur_replaced_by
        cur_id = None
        cur_name = ""
        cur_def = None
        cur_synonyms = []
        cur_parents = []
        cur_alt_ids = []
        cur_obsolete = False
        cur_replaced_by = None

    with obo_path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                if in_term:
                    flush()
                    in_term = False
                continue
            if line.startswith("["):
                if in_term:
                    flush()
                in_term = line == "[Term]"
                continue
            if not in_term:
                continue

            if line.startswith("id: "):
                cur_id = line[4:].strip()
            elif line.startswith("name: "):
                cur_name = line[6:].strip()
            elif line.startswith("def: "):
                cur_def = _extract_quoted(line[5:])
            elif line.startswith("synonym: "):
                syn = _extract_quoted(line[9:])
                if syn:
                    cur_synonyms.append(syn)
            elif line.startswith("is_a: "):
                parent_id = line[6:].split("!", 1)[0].strip().split()[0]
                cur_parents.append(parent_id)
            elif line.startswith("alt_id: "):
                alt = line[8:].strip().split()[0]
                cur_alt_ids.append(alt)
            elif line.startswith("is_obsolete: "):
                cur_obsolete = line[13:].strip().lower() == "true"
            elif line.startswith("replaced_by: "):
                if cur_replaced_by is None:
                    cur_replaced_by = line[13:].strip().split()[0]

    if in_term:
        flush()

    return Ontology(terms=terms, alt_to_id=alt_to_id, replaced_by=replaced_by)
