from datetime import datetime

from data.notification import NotificationSchema, NotificationUpdateSchema
from repositories.base import DatabaseProtocol
from repositories.notification_repository import NotificationRepository


class NotificationService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = NotificationRepository(db)

    async def list_notifications(self):
        return await self.repo.list_notifications()

    async def create_notification(self, notification: NotificationSchema):
        doc = notification.dict()
        doc["created_at"] = doc.get("created_at") or datetime.utcnow()
        return await self.repo.insert_notification(doc)

    async def update_notification(
        self, notification_id: str, updates: NotificationUpdateSchema
    ):
        data = {k: v for k, v in updates.dict().items() if v is not None}
        if not data:
            return 0
        return await self.repo.update_notification(notification_id, data)

    async def delete_notification(self, notification_id: str):
        return await self.repo.delete_notification(notification_id)
