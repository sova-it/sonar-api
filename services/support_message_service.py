from datetime import datetime

from data.support_message import SupportMessageSchema, SupportMessageUpdateSchema
from repositories.base import DatabaseProtocol
from repositories.support_message_repository import SupportMessageRepository


class SupportMessageService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = SupportMessageRepository(db)

    async def list_messages(self):
        return await self.repo.list_messages()

    async def create_message(self, message: SupportMessageSchema):
        message_dict = message.dict()
        message_dict["timestamp"] = message_dict.get("timestamp") or datetime.utcnow()
        return await self.repo.insert_message(message_dict)

    async def update_message(
        self, message_id: str, updates: SupportMessageUpdateSchema
    ):
        data = {k: v for k, v in updates.dict().items() if v is not None}
        if not data:
            return 0
        return await self.repo.update_message(message_id, data)

    async def delete_message(self, message_id: str):
        return await self.repo.delete_message(message_id)
