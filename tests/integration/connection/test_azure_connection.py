"""
Quick test script to verify Azure Cosmos DB connection
"""
import asyncio
import os
from pathlib import Path

from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import pytest
from typing import cast

BASE_DIR = Path(__file__).resolve().parents[3]
ENV_PATH = BASE_DIR / "app" / ".env"

# Load environment variables from the Backend/app/.env file if it exists
load_dotenv(ENV_PATH)

MONGO_URI = os.getenv('MONGO_URI')
DB_NAME = os.getenv('DB_NAME')
RUN_AZURE_CONNECTION_TESTS = os.getenv("RUN_AZURE_CONNECTION_TESTS") == "1"

async def _connection_diagnostics(mongo_uri: str, db_name: str):
    client = AsyncIOMotorClient(
        mongo_uri,
        serverSelectionTimeoutMS=60000,  # 60 seconds
        connectTimeoutMS=60000,
        socketTimeoutMS=60000
    )

    try:
        db = client[db_name]
        collections = await db.list_collection_names()
        collection_counts = {}
        for collection in collections:
            collection_counts[collection] = await db[collection].count_documents({})

        server_info = await client.server_info()
        return {
            "collections": collections,
            "collection_counts": collection_counts,
            "server_info": server_info,
        }
    finally:
        client.close()

@pytest.mark.asyncio
async def test_connection():
    if not MONGO_URI or not DB_NAME:
        pytest.skip("MONGO_URI/DB_NAME are not configured in Backend/app/.env")

    mongo_uri = cast(str, MONGO_URI)
    db_name = cast(str, DB_NAME)
    diagnostics = await _connection_diagnostics(mongo_uri, db_name)

    collections = diagnostics["collections"]
    collection_counts = diagnostics["collection_counts"]
    server_info = diagnostics["server_info"]

    assert isinstance(collections, list)
    assert set(collections) == set(collection_counts.keys())
    assert "version" in server_info and server_info["version"]

    for name, count in collection_counts.items():
        assert isinstance(count, int)
        assert count >= 0, f"Collection {name} returned a negative document count"

if __name__ == "__main__":
    try:
        if not MONGO_URI or not DB_NAME:
            raise RuntimeError("MONGO_URI/DB_NAME are not configured in Backend/app/.env")
        asyncio.run(_connection_diagnostics(cast(str, MONGO_URI), cast(str, DB_NAME)))
        print("Azure Cosmos DB connection checks passed.")
        exit(0)
    except Exception as exc:
        print(f"Azure Cosmos DB connection checks failed: {exc}")
        exit(1)
