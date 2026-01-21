import asyncio
from datetime import datetime

from config.database import database

db = database


async def delete_test_users():
    # users_col = db["users"]
    # users_col = db["volunteer_tasks"]
    # users_col = db["subevents"]
    users_col = db["events"]
    # users_col = db["volunteer_task_assignment"]

    cutoff = datetime(2025, 7, 15, 0, 0, 0)  # July 15, 2025 @ 00:00:00

    result = await users_col.delete_many({"created_at": {"$gte": cutoff}})
    # result = await users_col.delete_many({"assigned_at": {"$gte": cutoff}})
    print(f"🧹 Deleted {result.deleted_count} test users created after {cutoff}")


if __name__ == "__main__":
    asyncio.run(delete_test_users())


# cd .\Backend\App
# .\venv\Scripts\activate
# cd scripts/
# python '.\delete-don''t-try-toRun.py'
