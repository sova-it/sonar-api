from __future__ import annotations

import os
from typing import Final

from dotenv import load_dotenv

load_dotenv(override=False)


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Environment variable {name} is required")
    return value


MONGO_URI: Final[str] = _require_env("MONGO_URI")
DB_NAME: Final[str] = _require_env("DB_NAME")
API_URL: Final[str] = _require_env("API_URL")

__all__ = ["MONGO_URI", "DB_NAME", "API_URL"]
