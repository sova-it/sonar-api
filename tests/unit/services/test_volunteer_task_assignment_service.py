import asyncio
from datetime import datetime
from unittest.mock import AsyncMock

from data.volunteer_task_assignment import (
    VolunteerTaskAssignmentSchema,
    VolunteerTaskAssignmentUpdateSchema,
)
from services.volunteer_task_assignment_service import (
    VolunteerTaskAssignmentService,
)


def _build_service() -> VolunteerTaskAssignmentService:
    service = VolunteerTaskAssignmentService.__new__(VolunteerTaskAssignmentService)  # type: ignore[misc]
    service.repo = AsyncMock()
    return service


def run(coro):
    return asyncio.run(coro)


def _example_assignment(**overrides):
    data = {"volunteer_id": "vol1", "task_id": "task1"}
    data.update(overrides)
    return VolunteerTaskAssignmentSchema(**data)


def test_create_assignment_sets_timestamp():
    service = _build_service()
    assignment = _example_assignment(assigned_at=None)
    service.repo.insert_assignment.return_value = "assign123"

    result = run(service.create_assignment(assignment))

    assert result == "assign123"
    inserted = service.repo.insert_assignment.await_args.args[0]
    assert isinstance(inserted["assigned_at"], datetime)


def test_update_assignment_requires_changes():
    service = _build_service()
    result = run(
        service.update_assignment("assign1", VolunteerTaskAssignmentUpdateSchema())
    )
    assert result == 0
