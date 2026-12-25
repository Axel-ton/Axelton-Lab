"""Lightweight concept matching with an early retrieval threshold."""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass


def normalize_phrase(value: str) -> str:
    """Normalize words for deterministic, dependency-free alias matching."""
    return " ".join(re.findall(r"[a-z0-9]+", value.casefold()))


@dataclass(frozen=True)
class Concept:
    concept_id: str
    label: str
    aliases: tuple[str, ...] = ()
    domains: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.concept_id.strip() or not self.label.strip():
            raise ValueError("Concepts require an ID and label.")
        if not any(normalize_phrase(item) for item in (self.label, *self.aliases)):
            raise ValueError("Concepts require at least one searchable term.")


@dataclass(frozen=True)
class ConceptMatchResult:
    required_concepts: tuple[str, ...]
    matched_concepts: tuple[str, ...]
    checked_unmatched: tuple[str, ...]
    not_checked: tuple[str, ...]
    minimum_matches: int
    retrieval_eligible: bool

    @property
    def coverage_floor(self) -> float:
        """A lower bound on coverage when matching stopped early; not confidence."""
        if not self.required_concepts:
            return 0.0
        return len(self.matched_concepts) / len(self.required_concepts)


class ConceptIndex:
    """Small in-memory index; matching stops once the retrieval threshold is met."""

    def __init__(self, concepts: Iterable[Concept] = ()) -> None:
        self._concepts: dict[str, Concept] = {}
        for concept in concepts:
            self.register(concept)

    def register(self, concept: Concept) -> None:
        if concept.concept_id in self._concepts:
            raise ValueError(f"Concept already registered: {concept.concept_id}")
        self._concepts[concept.concept_id] = concept

    def get(self, concept_id: str) -> Concept | None:
        return self._concepts.get(concept_id)

    def match(
        self,
        required_concepts: Iterable[str],
        text: str,
        *,
        minimum_matches: int = 2,
    ) -> ConceptMatchResult:
        """Find enough distinct concept matches to retrieve a candidate.

        Unchecked concepts are reported separately from checked non-matches. A
        threshold match is retrieval eligibility only, never method approval.
        """
        required = tuple(dict.fromkeys(required_concepts))
        if not required:
            raise ValueError("At least one required concept is needed.")
        if minimum_matches < 1 or minimum_matches > len(required):
            raise ValueError("minimum_matches must be between 1 and required concept count.")
        unknown = tuple(item for item in required if item not in self._concepts)
        if unknown:
            raise ValueError(f"Unknown concept IDs: {', '.join(unknown)}")

        haystack = f" {normalize_phrase(text)} "
        matched: list[str] = []
        unmatched: list[str] = []

        for index, concept_id in enumerate(required):
            concept = self._concepts[concept_id]
            terms = (concept.label, *concept.aliases)
            found = any(
                f" {normalized} " in haystack
                for term in terms
                if (normalized := normalize_phrase(term))
            )
            if found:
                matched.append(concept_id)
                if len(matched) >= minimum_matches:
                    return ConceptMatchResult(
                        required_concepts=required,
                        matched_concepts=tuple(matched),
                        checked_unmatched=tuple(unmatched),
                        not_checked=required[index + 1:],
                        minimum_matches=minimum_matches,
                        retrieval_eligible=True,
                    )
            else:
                unmatched.append(concept_id)

        return ConceptMatchResult(
            required_concepts=required,
            matched_concepts=tuple(matched),
            checked_unmatched=tuple(unmatched),
            not_checked=(),
            minimum_matches=minimum_matches,
            retrieval_eligible=False,
        )
