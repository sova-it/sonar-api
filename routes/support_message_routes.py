from bson import ObjectId
from data.support_message import SupportMessageSchema, SupportMessageUpdateSchema
from dependencies import get_support_message_service
from fastapi import APIRouter, Depends
from routes.auth_routes import require_roles
from services.support_message_service import SupportMessageService

router = APIRouter(prefix="/support_messages", tags=["support_messages"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("", dependencies=[Depends(_admin_coordinator)])
async def list_messages(
    service: SupportMessageService = Depends(get_support_message_service),
):
    messages = await service.list_messages()
    return {"support_messages": messages}


@router.post("")
async def create_message(
    message: SupportMessageSchema,
    service: SupportMessageService = Depends(get_support_message_service),
):
    message_id = await service.create_message(message)
    return {"message": "Support message sent", "message_id": message_id}


@router.put("/{message_id}", dependencies=[Depends(_admin_coordinator)])
async def update_message(
    message_id: str,
    updates: SupportMessageUpdateSchema,
    service: SupportMessageService = Depends(get_support_message_service),
):
    if not ObjectId.is_valid(message_id):
        return {"warning": "Invalid message ID"}

    modified = await service.update_message(message_id, updates)
    if modified:
        return {"message": f"Support message {message_id} updated"}
    return {"warning": "No changes or message not found"}


@router.delete("/{message_id}", dependencies=[Depends(_admin)])
async def delete_message(
    message_id: str,
    service: SupportMessageService = Depends(get_support_message_service),
):
    if not ObjectId.is_valid(message_id):
        return {"error": "Invalid message ID"}

    deleted = await service.delete_message(message_id)
    if deleted:
        return {"message": f"Message {message_id} deleted"}
    return {"error": "Message not found"}
