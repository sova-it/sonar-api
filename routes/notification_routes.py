from bson import ObjectId
from data.notification import NotificationSchema, NotificationUpdateSchema
from dependencies import get_notification_service
from fastapi import APIRouter, Depends
from routes.auth_routes import require_roles
from services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])

_admin = require_roles("admin")
_admin_coordinator = require_roles("admin", "coordinator")


@router.get("")
async def list_notifications(
    service: NotificationService = Depends(get_notification_service),
):
    notifications = await service.list_notifications()
    return {"notifications": notifications}


@router.post("", dependencies=[Depends(_admin_coordinator)])
async def create_notification(
    notification: NotificationSchema,
    service: NotificationService = Depends(get_notification_service),
):
    notification_id = await service.create_notification(notification)
    return {"message": "Notification created", "notification_id": notification_id}


@router.put("/{notif_id}", dependencies=[Depends(_admin_coordinator)])
async def update_notification(
    notif_id: str,
    updates: NotificationUpdateSchema,
    service: NotificationService = Depends(get_notification_service),
):
    if not ObjectId.is_valid(notif_id):
        return {"warning": "Invalid notification ID"}

    modified = await service.update_notification(notif_id, updates)
    if modified:
        return {"message": f"Notification {notif_id} updated"}
    return {"warning": "No changes or notification not found"}


@router.delete("/{notif_id}", dependencies=[Depends(_admin)])
async def delete_notification(
    notif_id: str, service: NotificationService = Depends(get_notification_service)
):
    if not ObjectId.is_valid(notif_id):
        return {"error": "Invalid notification ID"}

    deleted = await service.delete_notification(notif_id)
    if deleted:
        return {"message": f"Notification {notif_id} deleted"}
    return {"error": "Notification not found"}
