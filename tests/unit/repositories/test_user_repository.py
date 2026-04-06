from bson import ObjectId
from repositories.user_repository import UserRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_users():
    repository, collection = build_repo(UserRepository)
    stub_find(collection, [{"_id": ObjectId()}])

    result = run(repository.list_users())

    assert len(result) == 1
    assert isinstance(result[0]["_id"], str)


def test_get_user_invalid_id():
    repository, _ = build_repo(UserRepository)
    assert run(repository.get_user("invalid")) is None


def test_get_user_success():
    repository, collection = build_repo(UserRepository)
    doc = {"_id": ObjectId()}
    collection.find_one.return_value = doc

    result = run(repository.get_user(str(doc["_id"])))
    assert result["_id"] == str(doc["_id"])


def test_insert_user_returns_id_string():
    repository, collection = build_repo(UserRepository)
    collection.insert_one.return_value.inserted_id = ObjectId()

    inserted = run(repository.insert_user({"name": "Test"}))
    assert isinstance(inserted, str)


def test_update_user_returns_modified():
    repository, collection = build_repo(UserRepository)
    collection.update_one.return_value.modified_count = 2

    modified = run(repository.update_user(obj_id_str(), {"role": "admin"}))
    assert modified == 2


def test_delete_user_returns_deleted_count():
    repository, collection = build_repo(UserRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_user(obj_id_str()))
    assert deleted == 1


def test_find_by_email_normalizes_id():
    repository, collection = build_repo(UserRepository)
    collection.find_one.return_value = {"_id": ObjectId()}

    user = run(repository.find_by_email("user@example.com"))
    assert isinstance(user["_id"], str)


def test_get_user_by_linked_athlete_id_normalizes_id():
    repository, collection = build_repo(UserRepository)
    collection.find_one.return_value = {"_id": ObjectId(), "linked_athlete_id": "SOVA-1"}

    user = run(repository.get_user_by_linked_athlete_id("SOVA-1"))

    assert user["linked_athlete_id"] == "SOVA-1"
    assert isinstance(user["_id"], str)


def test_get_user_by_linked_athlete_id_blank_returns_none():
    repository, collection = build_repo(UserRepository)

    user = run(repository.get_user_by_linked_athlete_id("   "))

    assert user is None
    collection.find_one.assert_not_called()


def test_user_has_role_true_when_document_found():
    repository, collection = build_repo(UserRepository)
    collection.find_one.return_value = {"_id": ObjectId()}

    assert run(repository.user_has_role(obj_id_str(), ["admin"]))
