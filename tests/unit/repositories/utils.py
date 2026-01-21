import asyncio
from typing import Any, Tuple, Type
from unittest.mock import AsyncMock

from bson import ObjectId


def run(coro):
    return asyncio.run(coro)


class AsyncCursor:
    def __init__(self, items):
        self._items = list(items)
        self._index = 0

    def __aiter__(self):
        self._index = 0
        return self

    async def __anext__(self):
        if self._index >= len(self._items):
            raise StopAsyncIteration
        item = self._items[self._index]
        self._index += 1
        return item


def build_repo(repo_cls: Type[Any]) -> Tuple[Any, AsyncMock]:
    db = AsyncMock()
    collection = AsyncMock()
    db.__getitem__.return_value = collection
    repository = repo_cls(db)
    return repository, collection


def obj_id_str() -> str:
    return str(ObjectId())


def stub_find(collection: AsyncMock, items):
    collection.find = lambda *args, **kwargs: AsyncCursor(items)
