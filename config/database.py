from motor.motor_asyncio import AsyncIOMotorClient

from . import DB_NAME, MONGO_URI

client = AsyncIOMotorClient(MONGO_URI)
database = client[DB_NAME]

__all__ = ["database"]
