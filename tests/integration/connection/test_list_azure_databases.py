"""
Script to list all databases and collections in Azure Cosmos DB
"""
import asyncio
import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

BASE_DIR = Path(__file__).resolve().parents[3]
ENV_PATH = BASE_DIR / "app" / ".env"

# Load environment variables
load_dotenv(ENV_PATH)

MONGO_URI = os.getenv("MONGO_URI")
RUN_AZURE_CONNECTION_TESTS = os.getenv("RUN_AZURE_CONNECTION_TESTS") == "1"


async def _list_database_metadata():
    client = AsyncIOMotorClient(
        MONGO_URI,
        serverSelectionTimeoutMS=60000,  # 60 seconds
        connectTimeoutMS=60000,
        socketTimeoutMS=60000,
    )

    try:
        db_list = await client.list_database_names()
        database_details = {}
        for db_name in db_list:
            db = client[db_name]
            collections = await db.list_collection_names()
            collection_counts = {}
            for collection in collections:
                collection_counts[collection] = await db[collection].count_documents({})

            database_details[db_name] = {
                "collections": collections,
                "collection_counts": collection_counts,
            }

        return {"databases": db_list, "database_details": database_details}
    finally:
        client.close()


@pytest.mark.asyncio
async def test_list_azure_databases():

    if not MONGO_URI:
        pytest.skip("MONGO_URI is not configured in Backend/app/.env")

    diagnostics = await _list_database_metadata()

    db_list = diagnostics["databases"]
    db_details = diagnostics["database_details"]

    assert isinstance(db_list, list)
    assert db_list, "No databases returned from Azure Cosmos DB"
    assert set(db_list) == set(db_details.keys())

    for db_name, details in db_details.items():
        collections = details["collections"]
        counts = details["collection_counts"]

        assert isinstance(collections, list)
        assert set(collections) == set(counts.keys())

        for coll_name, count in counts.items():
            assert isinstance(count, int)
            assert count >= 0, f"Collection {db_name}.{coll_name} returned a negative count"


if __name__ == "__main__":
    try:
        results = asyncio.run(_list_database_metadata())
        print("Azure Cosmos DB databases detected:")
        for db, details in results["database_details"].items():
            print(f"- {db}: {len(details['collections'])} collections")
        exit(0)
    except Exception as exc:
        print(f"Failed to list Azure Cosmos DB databases: {exc}")
        exit(1)
