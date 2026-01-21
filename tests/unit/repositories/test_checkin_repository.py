from datetime import datetime, timezone

from repositories.checkin_repository import CheckinRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def _timestamp():
    return datetime.now(tz=timezone.utc)


def test_list_checkins():
    repository, collection = build_repo(CheckinRepository)
    stub_find(collection, [{"_id": obj_id_str()}])

    result = run(repository.list_checkins())
    assert len(result) == 1


def test_insert_checkin_returns_id():
    repository, collection = build_repo(CheckinRepository)
    collection.insert_one.return_value.inserted_id = obj_id_str()

    inserted = run(repository.insert_checkin({"user_id": "u1"}))
    assert isinstance(inserted, str)


def test_find_existing_event_checkin_queries_collection():
    repository, collection = build_repo(CheckinRepository)
    run(repository.find_existing_event_checkin("user1", "event1", _timestamp()))
    collection.find_one.assert_awaited_once()


def test_find_event_checkins_for_users_returns_map():
    repository, collection = build_repo(CheckinRepository)
    stub_find(collection, [{"user_id": "u1"}, {"user_id": "u2"}])

    result = run(repository.find_event_checkins_for_users(["u1", "u2"], "event1"))
    assert set(result.keys()) == {"u1", "u2"}
