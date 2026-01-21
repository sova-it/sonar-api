from bson import ObjectId
from repositories.event_repository import EventRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_events():
    repository, collection = build_repo(EventRepository)
    stub_find(collection, [{"_id": ObjectId()}])

    result = run(repository.list_events())
    assert len(result) == 1
    assert isinstance(result[0]["_id"], str)


def test_insert_event():
    repository, collection = build_repo(EventRepository)
    collection.insert_one.return_value.inserted_id = ObjectId()

    inserted = run(repository.insert_event({"title": "Event"}))
    assert isinstance(inserted, str)


def test_update_event():
    repository, collection = build_repo(EventRepository)
    collection.update_one.return_value.modified_count = 1

    modified = run(repository.update_event(obj_id_str(), {"title": "New"}))
    assert modified == 1


def test_delete_event():
    repository, collection = build_repo(EventRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_event(obj_id_str()))
    assert deleted == 1


def test_get_event_invalid_id():
    repository, _ = build_repo(EventRepository)
    assert run(repository.get_event("invalid")) is None


def test_get_event_success():
    repository, collection = build_repo(EventRepository)
    doc = {"_id": ObjectId(), "title": "Event"}
    collection.find_one.return_value = doc

    result = run(repository.get_event(str(doc["_id"])))
    assert result["_id"] == str(doc["_id"])


def test_find_by_ids_returns_map():
    repository, collection = build_repo(EventRepository)
    docs = [{"_id": ObjectId(), "title": "A"}, {"_id": ObjectId(), "title": "B"}]
    stub_find(collection, docs)

    ids = [str(doc["_id"]) for doc in docs]
    result = run(repository.find_by_ids(ids))

    assert set(result.keys()) == set(ids)
