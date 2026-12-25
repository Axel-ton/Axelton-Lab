"""Small orchestration boundary; execution adapters are injected, never implicit."""
from collections.abc import Callable
from typing import Any
from core.task_manager import TaskRecord


class Orchestrator:
    def __init__(self, executor: Callable[[TaskRecord], Any] | None = None) -> None:
        self._executor = executor

    def prepare(self, task: TaskRecord) -> TaskRecord:
        """Prepare a task for review; this method never performs external actions."""
        if task.status.value == "draft":
            from core.task_manager import TaskStatus
            task.status = TaskStatus.AWAITING_APPROVAL
        return task

    def execute_approved(self, task: TaskRecord) -> Any:
        if self._executor is None:
            raise RuntimeError("No executor configured.")
        task.mark_running()
        return self._executor(task)
