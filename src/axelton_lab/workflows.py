"""Workflow planning helpers; no arbitrary shell or network execution is performed."""

from .models import MicroAction, WorkflowRecord


def create_workflow(name: str, actions: list[MicroAction] | None = None) -> WorkflowRecord:
    """Create a draft workflow from an optional ordered action list."""
    record = WorkflowRecord(name=name)
    for action in actions or []:
        record.add_action(action)
    return record


def validate_workflow(record: WorkflowRecord) -> list[str]:
    """Return validation issues without mutating the workflow."""
    issues: list[str] = []
    if not record.name.strip():
        issues.append("Workflow name must not be empty.")
    if not record.actions:
        issues.append("Workflow must contain at least one micro-action.")
    seen: set[str] = set()
    for action in record.actions:
        if action.action_id in seen:
            issues.append(f"Duplicate action_id: {action.action_id}")
        seen.add(action.action_id)
        if not action.title.strip():
            issues.append(f"Action {action.action_id} has an empty title.")
    return issues
