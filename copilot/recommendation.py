"""Recommendation data structures; recommendations are not execution authority."""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Recommendation:
    summary: str
    rationale: str
    next_actions: list[str] = field(default_factory=list)
    confidence: float | None = None
    evidence_refs: list[str] = field(default_factory=list)
    caveats: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
