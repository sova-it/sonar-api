import random

from repositories.base import DatabaseProtocol

ROLE_RANGES = {
    "admin": (10, 19),
    "coordinator": (200, 299),
    "volunteer": (3000, 3999),
    "athlete": (40000, 49999),
    "guardian": (50000, 59999),
}


async def generate_unique_member_id(role: str, db: DatabaseProtocol) -> int:
    if role not in ROLE_RANGES:
        raise ValueError(f"Unsupported role for member_id: {role}")

    start, end = ROLE_RANGES[role]

    for _ in range(100):  # try 100 times to find an unused ID
        candidate = random.randint(start, end)
        user = await db["users"].find_one({"member_id": candidate})
        if not user:
            return candidate

    raise ValueError(
        f"Could not generate unique member_id for role '{role}' — range full."
    )
