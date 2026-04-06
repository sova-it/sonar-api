from bson import ObjectId
from data.volunteer_task_assignment import (
    VolunteerTaskAssignmentSchema,
    VolunteerTaskAssignmentUpdateSchema,
)
from dependencies import get_volunteer_task_assignment_service
from fastapi import APIRouter, Depends
from routes.auth_routes import require_roles
from services.volunteer_task_assignment_service import VolunteerTaskAssignmentService

router = APIRouter(
    prefix="/volunteer_task_assignment", tags=["volunteer_task_assignment"]
)

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("", dependencies=[Depends(_admin_coordinator)])
async def list_assignments(
    service: VolunteerTaskAssignmentService = Depends(
        get_volunteer_task_assignment_service
    ),
):
    assignments = await service.list_assignments()
    return {"assignments": assignments}


@router.post("", dependencies=[Depends(_admin_coordinator)])
async def create_assignment(
    data: VolunteerTaskAssignmentSchema,
    service: VolunteerTaskAssignmentService = Depends(
        get_volunteer_task_assignment_service
    ),
):
    assignment_id = await service.create_assignment(data)
    return {"message": "Assignment created", "assignment_id": assignment_id}


@router.put("/{assignment_id}", dependencies=[Depends(_admin_coordinator)])
async def update_assignment(
    assignment_id: str,
    updates: VolunteerTaskAssignmentUpdateSchema,
    service: VolunteerTaskAssignmentService = Depends(
        get_volunteer_task_assignment_service
    ),
):
    if not ObjectId.is_valid(assignment_id):
        return {"warning": "Invalid assignment ID"}

    modified = await service.update_assignment(assignment_id, updates)
    if modified:
        return {"message": f"Assignment {assignment_id} updated"}
    return {"warning": "No changes or assignment not found"}


@router.delete("/{assignment_id}", dependencies=[Depends(_admin)])
async def delete_assignment(
    assignment_id: str,
    service: VolunteerTaskAssignmentService = Depends(
        get_volunteer_task_assignment_service
    ),
):
    if not ObjectId.is_valid(assignment_id):
        return {"error": "Invalid assignment ID"}

    deleted = await service.delete_assignment(assignment_id)
    if deleted:
        return {"message": f"Assignment {assignment_id} deleted"}
    return {"error": "Assignment not found"}
