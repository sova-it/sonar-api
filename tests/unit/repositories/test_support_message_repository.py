from repositories.support_message_repository import SupportMessageRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_messages():
    repository, collection = build_repo(SupportMessageRepository)
    stub_find(collection, [{"_id": obj_id_str()}])

    result = run(repository.list_messages())
    assert len(result) == 1


def test_insert_message():
    repository, collection = build_repo(SupportMessageRepository)
    collection.insert_one.return_value.inserted_id = obj_id_str()

    inserted = run(repository.insert_message({"content": "hi"}))
    assert isinstance(inserted, str)


def test_update_message():
    repository, collection = build_repo(SupportMessageRepository)
    collection.update_one.return_value.modified_count = 1

    modified = run(repository.update_message(obj_id_str(), {"content": "updated"}))
    assert modified == 1


def test_delete_message():
    repository, collection = build_repo(SupportMessageRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_message(obj_id_str()))
    assert deleted == 1
