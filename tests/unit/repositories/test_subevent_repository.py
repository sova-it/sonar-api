from bson import ObjectId
from repositories.subevent_repository import SubeventRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_subevents():
    repository, collection = build_repo(SubeventRepository)
    stub_find(collection, [{"_id": ObjectId()}])

    result = run(repository.list_subevents())
    assert len(result) == 1


def test_insert_subevent():
    repository, collection = build_repo(SubeventRepository)
    collection.insert_one.return_value.inserted_id = ObjectId()

    inserted = run(repository.insert_subevent({"title": "Heat"}))
    assert isinstance(inserted, str)


def test_get_subevent_invalid():
    repository, _ = build_repo(SubeventRepository)
    assert run(repository.get_subevent("bad-id")) is None


def test_get_subevent_success():
    repository, collection = build_repo(SubeventRepository)
    doc = {"_id": ObjectId()}
    collection.find_one.return_value = doc

    result = run(repository.get_subevent(str(doc["_id"])))
    assert result["_id"] == str(doc["_id"])


def test_find_by_ids_projection():
    repository, collection = build_repo(SubeventRepository)
    docs = [{"_id": ObjectId()}]
    stub_find(collection, docs)

    ids = [str(doc["_id"]) for doc in docs]
    result = run(repository.find_by_ids(ids, {"title": 1}))
    assert list(result.keys()) == ids
