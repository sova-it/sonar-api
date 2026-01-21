from repositories.notification_repository import NotificationRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_notifications():
    repository, collection = build_repo(NotificationRepository)
    stub_find(collection, [{"_id": obj_id_str()}])

    result = run(repository.list_notifications())
    assert len(result) == 1


def test_insert_notification_returns_id():
    repository, collection = build_repo(NotificationRepository)
    collection.insert_one.return_value.inserted_id = obj_id_str()

    inserted = run(repository.insert_notification({"message": "hello"}))
    assert isinstance(inserted, str)


def test_update_notification_returns_modified():
    repository, collection = build_repo(NotificationRepository)
    collection.update_one.return_value.modified_count = 1

    modified = run(repository.update_notification(obj_id_str(), {"message": "updated"}))
    assert modified == 1


def test_delete_notification_returns_deleted():
    repository, collection = build_repo(NotificationRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_notification(obj_id_str()))
    assert deleted == 1
