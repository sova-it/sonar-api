import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

from data.volunteer_task import VolunteerTaskSchema, VolunteerTaskUpdateSchema
from services.volunteer_task_service import VolunteerTaskService


def _build_service() -> VolunteerTaskService:
    service = VolunteerTaskService.__new__(VolunteerTaskService)  # type: ignore[misc]
    service.repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_task(**overrides):
    data = {"title": "Task", "description": "Help desk"}
    data.update(overrides)
    return VolunteerTaskSchema(**data)


def test_create_task_sets_timestamp():
    service = _build_service()
    task = _example_task(created_at=None)
    service.repo.insert_task.return_value = "task123"

    result = run(service.create_task(task))

    assert result == "task123"
    inserted = service.repo.insert_task.await_args.args[0]
    assert isinstance(inserted["created_at"], datetime)


def test_update_task_requires_body():
    service = _build_service()
    result = run(service.update_task("task1", VolunteerTaskUpdateSchema()))
    assert result == 0
