"""Create and track human-directed workflow tasks."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class TaskStatus(str, Enum):
    DRAFT = "draft"
    READY = "ready"
    AWAITING_APPROVAL = "awaiting_approval"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskRecord:
    """Traceable task record; consequential actions require explicit approval."""
    title: str
    input_summary: str
    proposed_action: str
    task_id: str = field(default_factory=lambda: str(uuid4()))
    status: TaskStatus = TaskStatus.DRAFT
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    output_summary: str | None = None
    approval_required: bool = True
    approved_by: str | None = None
    approval_note: str | None = None
    evidence_refs: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def approve(self, approver: str, note: str = "") -> None:
        if not approver.strip():
            raise ValueError("An identifiable approver is required.")
        if self.status not in {TaskStatus.DRAFT, TaskStatus.READY, TaskStatus.AWAITING_APPROVAL}:
            raise ValueError(f"Cannot approve a task in state: {self.status.value}")
        self.approved_by = approver
        self.approval_note = note
        self.status = TaskStatus.READY
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def mark_running(self) -> None:
        if self.approval_required and not self.approved_by:
            raise PermissionError("Task requires explicit human approval before execution.")
        if self.status != TaskStatus.READY:
            raise ValueError("Only ready tasks may run.")
        self.status = TaskStatus.RUNNING
        self.updated_at = datetime.now(timezone.utc).isoformat()
