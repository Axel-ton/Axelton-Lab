"""Stable, minimal schemas for traceable workflow records."""
from dataclasses import asdict
from core.task_manager import TaskRecord


def task_to_dict(task: TaskRecord) -> dict:
    data = asdict(task)
    data["status"] = task.status.value
    return data
