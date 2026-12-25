"""Typed data structures shared across Axelton Lab modules."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


def utc_now() -> datetime:
    """Return an aware UTC timestamp."""
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class MicroAction:
    """A proposed unit of work; execution remains an explicit separate step."""

    title: str
    description: str = ""
    domain: str = "general"
    action_id: str = field(default_factory=lambda: str(uuid4()))
    inputs: dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowRecord:
    """An auditable record of a workflow's planning or execution state."""

    name: str
    actions: list[MicroAction] = field(default_factory=list)
    status: str = "draft"
    created_at: datetime = field(default_factory=utc_now)
    record_id: str = field(default_factory=lambda: str(uuid4()))

    def add_action(self, action: MicroAction) -> None:
        if self.status != "draft":
            raise ValueError("Actions can only be added while a workflow is in draft state.")
        self.actions.append(action)
