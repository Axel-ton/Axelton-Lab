"""Break goals into reviewable, bounded micro-actions."""
from dataclasses import dataclass


@dataclass(frozen=True)
class MicroAction:
    title: str
    rationale: str
    estimated_minutes: int | None = None
    requires_external_effect: bool = False
    requires_approval: bool = True
