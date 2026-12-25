"""Traceable links between concepts and methods across research projects."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from uuid import uuid4


class LinkRelation(StrEnum):
    SHARED_CONCEPT = "shared_concept"
    RELATED_CONCEPT = "related_concept"
    METHOD_TRANSFER = "method_transfer"


class LinkStatus(StrEnum):
    PROPOSED = "proposed"
    REVIEWED = "reviewed"
    VALIDATED = "validated"
    REJECTED = "rejected"


@dataclass(frozen=True)
class KnowledgeLink:
    source_project: str
    source_concept_id: str
    target_project: str
    target_concept_id: str
    relation: LinkRelation
    evidence_refs: tuple[str, ...] = ()
    status: LinkStatus = LinkStatus.PROPOSED
    link_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        for value in (
            self.source_project, self.source_concept_id,
            self.target_project, self.target_concept_id,
        ):
            if not value.strip():
                raise ValueError("Knowledge links require both projects and concept IDs.")
        if self.source_project == self.target_project and self.source_concept_id == self.target_concept_id:
            raise ValueError("A knowledge link must connect distinct project/concept endpoints.")
        if self.status == LinkStatus.VALIDATED and not self.evidence_refs:
            raise ValueError("Validated links require at least one evidence reference.")


class KnowledgeLinkIndex:
    """Indexes proposed and validated cross-project relationships without merging histories."""

    def __init__(self) -> None:
        self._links: dict[str, KnowledgeLink] = {}

    def add(self, link: KnowledgeLink) -> None:
        if link.link_id in self._links:
            raise ValueError(f"Knowledge link already registered: {link.link_id}")
        self._links[link.link_id] = link

    def for_concept(self, concept_id: str) -> tuple[KnowledgeLink, ...]:
        return tuple(
            link for link in self._links.values()
            if concept_id in (link.source_concept_id, link.target_concept_id)
        )

    def validated_method_transfers(self, concept_id: str) -> tuple[KnowledgeLink, ...]:
        return tuple(
            link for link in self.for_concept(concept_id)
            if link.relation == LinkRelation.METHOD_TRANSFER
            and link.status == LinkStatus.VALIDATED
            and bool(link.evidence_refs)
        )
