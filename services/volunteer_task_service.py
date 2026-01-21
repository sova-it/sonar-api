from datetime import datetime

from data.volunteer_task import VolunteerTaskSchema, VolunteerTaskUpdateSchema
from repositories.base import DatabaseProtocol
from repositories.volunteer_task_repository import VolunteerTaskRepository


class VolunteerTaskService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = VolunteerTaskRepository(db)

    async def list_tasks(self):
        return await self.repo.list_tasks()

    async def create_task(self, task: VolunteerTaskSchema):
        task_dict = task.dict()
        task_dict["created_at"] = task_dict.get("created_at") or datetime.utcnow()
        return await self.repo.insert_task(task_dict)

    async def update_task(self, task_id: str, updates: VolunteerTaskUpdateSchema):
        data = {k: v for k, v in updates.dict().items() if v is not None}
        if not data:
            return 0
        return await self.repo.update_task(task_id, data)

    async def delete_task(self, task_id: str):
        return await self.repo.delete_task(task_id)
