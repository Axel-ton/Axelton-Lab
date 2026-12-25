"""Connect concept retrieval, cross-project links, and method-transfer assessment."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from .concept_index import ConceptIndex, ConceptMatchResult
from .knowledge_links import KnowledgeLink, KnowledgeLinkIndex
from .method_transfer import ReusableMethod, TransferAssessment, evaluate_method_transfer


@dataclass(frozen=True)
class ResearchCandidate:
    method: ReusableMethod
    concept_match: ConceptMatchResult
    transfer: TransferAssessment
    related_links: tuple[KnowledgeLink, ...]


class ResearchConvergenceEngine:
    """Find reusable methods without merging project histories or granting execution."""

    def __init__(
        self,
        *,
        concept_index: ConceptIndex,
        knowledge_links: KnowledgeLinkIndex,
        methods: Iterable[ReusableMethod],
    ) -> None:
        self._concept_index = concept_index
        self._knowledge_links = knowledge_links
        self._methods = tuple(methods)

    def find_candidates(
        self,
        mission_text: str,
        *,
        known_context: Mapping[str, str] | None = None,
        minimum_matches: int = 2,
    ) -> tuple[ResearchCandidate, ...]:
        """Retrieve after enough distinct concept matches, then assess applicability."""
        context = known_context or {}
        candidates: list[ResearchCandidate] = []
        for method in self._methods:
            match = self._concept_index.match(
                method.concept_ids,
                mission_text,
                minimum_matches=minimum_matches,
            )
            if not match.retrieval_eligible:
                continue

            assessment = evaluate_method_transfer(
                method,
                mission_concepts=set(match.matched_concepts),
                unassessed_concepts=set(match.not_checked),
                known_context=context,
                minimum_matches=minimum_matches,
            )
            if not assessment.can_propose:
                continue

            links_by_id = {
                link.link_id: link
                for concept_id in match.matched_concepts
                for link in self._knowledge_links.for_concept(concept_id)
            }
            candidates.append(
                ResearchCandidate(
                    method=method,
                    concept_match=match,
                    transfer=assessment,
                    related_links=tuple(links_by_id.values()),
                )
            )

        return tuple(
            sorted(candidates, key=lambda item: item.transfer.confidence_score, reverse=True)
        )
