from __future__ import annotations

import asyncio

import pytest
from utils import member_id


class FakeCollection:
    def __init__(self, responses: list[object]):
        self._responses = responses
        self.calls = 0

    async def find_one(self, query):
        response = self._responses[self.calls]
        self.calls += 1
        return response


class FakeDatabase:
    def __init__(self, collection):
        self.collection = collection

    def __getitem__(self, _):
        return self.collection


def test_generate_member_id_returns_unused(monkeypatch):
    collection = FakeCollection(responses=[None])
    db = FakeDatabase(collection)

    start, _ = member_id.ROLE_RANGES["volunteer"]
    monkeypatch.setattr(member_id.random, "randint", lambda _a, _b: start)

    result = asyncio.run(member_id.generate_unique_member_id("volunteer", db))

    assert result == start
    assert collection.calls == 1


def test_generate_member_id_invalid_role(monkeypatch):
    db = FakeDatabase(FakeCollection([None]))

    with pytest.raises(ValueError):
        asyncio.run(member_id.generate_unique_member_id("invalid-role", db))


def test_generate_member_id_exhausts_range(monkeypatch):
    collection = FakeCollection(responses=[{"_id": 1}] * 100)
    db = FakeDatabase(collection)

    counter = {"value": 0}

    def fake_randint(a, b):
        counter["value"] += 1
        return a

    monkeypatch.setattr(member_id.random, "randint", fake_randint)

    with pytest.raises(ValueError):
        asyncio.run(member_id.generate_unique_member_id("admin", db))

    assert counter["value"] == 100
