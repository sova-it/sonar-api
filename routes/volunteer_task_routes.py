from bson import ObjectId
from data.volunteer_task import VolunteerTaskSchema, VolunteerTaskUpdateSchema
from dependencies import get_volunteer_task_service
from fastapi import APIRouter, Depends
from routes.auth_routes import require_roles
from services.volunteer_task_service import VolunteerTaskService

router = APIRouter(prefix="/volunteer_tasks", tags=["volunteer_tasks"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("")
async def list_volunteer_tasks(
    service: VolunteerTaskService = Depends(get_volunteer_task_service),
):
    tasks = await service.list_tasks()
    return {"volunteer_tasks": tasks}


@router.post("", dependencies=[Depends(_admin_coordinator)])
async def create_task(
    task: VolunteerTaskSchema,
    service: VolunteerTaskService = Depends(get_volunteer_task_service),
):
    task_id = await service.create_task(task)
    return {"message": "Volunteer task created", "task_id": task_id}


@router.put("/{task_id}", dependencies=[Depends(_admin_coordinator)])
async def update_task(
    task_id: str,
    updates: VolunteerTaskUpdateSchema,
    service: VolunteerTaskService = Depends(get_volunteer_task_service),
):
    if not ObjectId.is_valid(task_id):
        return {"warning": "Invalid task ID"}

    modified = await service.update_task(task_id, updates)
    if modified:
        return {"message": f"Task {task_id} updated"}
    return {"warning": "No changes or task not found"}


@router.delete("/{task_id}", dependencies=[Depends(_admin)])
async def delete_task(
    task_id: str, service: VolunteerTaskService = Depends(get_volunteer_task_service)
):
    if not ObjectId.is_valid(task_id):
        return {"error": "Invalid task ID"}

    deleted = await service.delete_task(task_id)
    if deleted:
        return {"message": f"Task {task_id} deleted"}
    return {"error": "Task not found"}
