from __future__ import annotations

import importlib
import sys
import types


def test_database_uses_async_client(monkeypatch):
    import config

    monkeypatch.setenv("MONGO_URI", "mongodb://db-test")
    monkeypatch.setenv("DB_NAME", "testing")
    importlib.reload(config)

    created_uri = {}

    class FakeClient:
        def __init__(self, uri):
            created_uri["value"] = uri

        def __getitem__(self, name):
            return {"db": name}

    fake_motor = types.SimpleNamespace(AsyncIOMotorClient=FakeClient)
    monkeypatch.setitem(sys.modules, "motor.motor_asyncio", fake_motor)
    sys.modules.pop("config.database", None)

    database_module = importlib.import_module("config.database")

    assert created_uri["value"] == "mongodb://db-test"
    assert database_module.database == {"db": "testing"}
