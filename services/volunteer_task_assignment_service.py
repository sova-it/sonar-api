from datetime import datetime

from data.volunteer_task_assignment import (
    VolunteerTaskAssignmentSchema,
    VolunteerTaskAssignmentUpdateSchema,
)
from repositories.base import DatabaseProtocol
from repositories.volunteer_task_assignment_repository import (
    VolunteerTaskAssignmentRepository,
)


class VolunteerTaskAssignmentService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = VolunteerTaskAssignmentRepository(db)

    async def list_assignments(self):
        return await self.repo.list_assignments()

    async def create_assignment(self, assignment: VolunteerTaskAssignmentSchema):
        doc = assignment.dict()
        doc["assigned_at"] = doc.get("assigned_at") or datetime.utcnow()
        return await self.repo.insert_assignment(doc)

    async def update_assignment(
        self, assignment_id: str, updates: VolunteerTaskAssignmentUpdateSchema
    ):
        data = {k: v for k, v in updates.dict().items() if v is not None}
        if not data:
            return 0
        return await self.repo.update_assignment(assignment_id, data)

    async def delete_assignment(self, assignment_id: str):
        return await self.repo.delete_assignment(assignment_id)
