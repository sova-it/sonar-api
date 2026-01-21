from repositories.volunteer_task_repository import VolunteerTaskRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_tasks():
    repository, collection = build_repo(VolunteerTaskRepository)
    stub_find(collection, [{"_id": obj_id_str()}])

    result = run(repository.list_tasks())
    assert len(result) == 1


def test_insert_task():
    repository, collection = build_repo(VolunteerTaskRepository)
    collection.insert_one.return_value.inserted_id = obj_id_str()

    inserted = run(repository.insert_task({"title": "Task"}))
    assert isinstance(inserted, str)


def test_update_task():
    repository, collection = build_repo(VolunteerTaskRepository)
    collection.update_one.return_value.modified_count = 2

    modified = run(repository.update_task(obj_id_str(), {"title": "Updated"}))
    assert modified == 2


def test_delete_task():
    repository, collection = build_repo(VolunteerTaskRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_task(obj_id_str()))
    assert deleted == 1
