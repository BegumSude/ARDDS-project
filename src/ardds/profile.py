"""Three-state patient phenotype profile with label isolation (U4 / R2 / R9)."""

from __future__ import annotations

from typing import Any, Iterable

from ardds.ontology import Ontology

VALID_STATUSES = frozenset({"present", "absent", "unknown"})


class Profile:
    """Three-state patient phenotype profile (present/observed, absent/excluded, unknown).

    Stores no diagnosis, gene, or variant labels (R9 label isolation).
    Age and sex are stored for context only and never used in ranking.
    """

    __slots__ = ("observed", "excluded", "unknown", "age", "sex", "_onto")

    def __init__(
        self,
        observed: Iterable[str] | None = None,
        excluded: Iterable[str] | None = None,
        unknown: Iterable[str] | None = None,
        age: str | int | float | None = None,
        sex: str | None = None,
        onto: Ontology | None = None,
    ) -> None:
        self._onto = onto
        self.age = age
        self.sex = sex
        self.observed: set[str] = set()
        self.excluded: set[str] = set()
        self.unknown: set[str] = set()

        for t in unknown or ():
            self.set_status(t, "unknown")
        for t in excluded or ():
            self.set_status(t, "absent")
        for t in observed or ():
            self.set_status(t, "present")

    def _canon(self, term: str, onto: Ontology | None = None) -> str:
        t = term.strip()
        o = onto if onto is not None else self._onto
        return o.canon(t) if o is not None else t

    def set_status(
        self, term: str, status: str, onto: Ontology | None = None
    ) -> str:
        """Assign a term to exactly one state ('present', 'absent', or 'unknown')."""
        if status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status {status!r}; expected one of {sorted(VALID_STATUSES)}"
            )
        cid = self._canon(term, onto=onto)
        self.observed.discard(cid)
        self.excluded.discard(cid)
        self.unknown.discard(cid)
        if status == "present":
            self.observed.add(cid)
        elif status == "absent":
            self.excluded.add(cid)
        else:
            self.unknown.add(cid)
        return cid

    def remove(self, term: str, onto: Ontology | None = None) -> None:
        """Remove a term from all state sets."""
        cid = self._canon(term, onto=onto)
        self.observed.discard(cid)
        self.excluded.discard(cid)
        self.unknown.discard(cid)

    def to_dict(self) -> dict[str, Any]:
        """Serialize profile to a JSON-safe dict."""
        return {
            "observed": sorted(self.observed),
            "excluded": sorted(self.excluded),
            "unknown": sorted(self.unknown),
            "age": self.age,
            "sex": self.sex,
        }

    @classmethod
    def from_dict(
        cls, data: dict[str, Any], onto: Ontology | None = None
    ) -> Profile:
        """Deserialize a Profile, strictly ignoring any non-profile label fields (R9)."""
        return cls(
            observed=data.get("observed") or (),
            excluded=data.get("excluded") or (),
            unknown=data.get("unknown") or (),
            age=data.get("age"),
            sex=data.get("sex"),
            onto=onto,
        )
