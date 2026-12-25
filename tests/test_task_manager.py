import pytest
from core.task_manager import TaskRecord, TaskStatus

def test_task_requires_approval_before_running():
    task = TaskRecord(title='Test', input_summary='input', proposed_action='action')
    task.status = TaskStatus.READY
    with pytest.raises(PermissionError):
        task.mark_running()

def test_approved_task_can_enter_running_state():
    task = TaskRecord(title='Test', input_summary='input', proposed_action='action')
    task.approve('owner')
    task.mark_running()
    assert task.status == TaskStatus.RUNNING
