"""Workflow state definitions shared by modules and integrations."""
from enum import StrEnum


class WorkflowState(StrEnum):
    IDLE = "idle"
    PREPARING = "preparing"
    REVIEW = "review"
    APPROVED = "approved"
    EXECUTING = "executing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
