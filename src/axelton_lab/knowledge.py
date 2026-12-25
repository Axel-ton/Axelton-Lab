"""Provider-neutral knowledge retrieval with explicit provenance and trust states."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from hashlib import sha256
from typing import Protocol
from uuid import uuid4

from .mission import KnowledgeGap


class KnowledgeStatus(StrEnum):
    UNREVIEWED = "unreviewed"
    REVIEWED = "reviewed"
    CORROBORATED = "corroborated"
    REJECTED = "rejected"


@dataclass(frozen=True)
class RetrievedDocument:
    source_id: str
    title: str
    content: str
    retrieved_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    document_id: str = field(default_factory=lambda: str(uuid4()))
    content_sha256: str = ""
    status: KnowledgeStatus = KnowledgeStatus.UNREVIEWED

    def __post_init__(self) -> None:
        if not self.source_id.strip() or not self.title.strip():
            raise ValueError("Retrieved documents require a source ID and title.")
        if not self.content.strip():
            raise ValueError("Retrieved document content must not be empty.")
        calculated = sha256(self.content.encode("utf-8")).hexdigest()
        if self.content_sha256 and self.content_sha256 != calculated:
            raise ValueError("Document content hash does not match its content.")
        object.__setattr__(self, "content_sha256", calculated)


class KnowledgeSource(Protocol):
    """A read-only source adapter. Implementations must not execute retrieved content."""
    def search(self, query: str) -> list[RetrievedDocument]: ...


@dataclass(frozen=True)
class GapRetrieval:
    gap_id: str
    query: str
    documents: tuple[RetrievedDocument, ...]


class KnowledgeRetriever:
    def __init__(self, sources: list[KnowledgeSource]) -> None:
        self._sources = tuple(sources)

    def retrieve(self, gap: KnowledgeGap) -> GapRetrieval:
        """Search configured sources; all returned material remains unreviewed."""
        query = f"{gap.dimension}: {gap.question}"
        documents: list[RetrievedDocument] = []
        for source in self._sources:
            documents.extend(source.search(query))
        return GapRetrieval(gap_id=gap.gap_id, query=query, documents=tuple(documents))
