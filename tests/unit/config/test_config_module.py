from __future__ import annotations

import importlib

import pytest


def reload_config(monkeypatch, mongo_uri="mongodb://test", db_name="unit_db"):
    monkeypatch.setenv("MONGO_URI", mongo_uri)
    monkeypatch.setenv("DB_NAME", db_name)

    import config

    return importlib.reload(config)


def test_require_env_returns_value(monkeypatch):
    config = reload_config(monkeypatch)

    assert config._require_env("MONGO_URI") == "mongodb://test"


def test_require_env_missing_raises(monkeypatch):
    config = reload_config(monkeypatch)
    monkeypatch.delenv("MISSING_ENV", raising=False)

    with pytest.raises(RuntimeError):
        config._require_env("MISSING_ENV")


def test_module_constants_use_environment(monkeypatch):
    config = reload_config(
        monkeypatch, mongo_uri="mongodb://override", db_name="override_db"
    )

    assert config.MONGO_URI == "mongodb://override"
    assert config.DB_NAME == "override_db"
