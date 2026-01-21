from repositories.volunteer_task_assignment_repository import (
    VolunteerTaskAssignmentRepository,
)

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_assignments():
    repository, collection = build_repo(VolunteerTaskAssignmentRepository)
    stub_find(collection, [{"_id": obj_id_str()}])

    result = run(repository.list_assignments())
    assert len(result) == 1


def test_insert_assignment():
    repository, collection = build_repo(VolunteerTaskAssignmentRepository)
    collection.insert_one.return_value.inserted_id = obj_id_str()

    inserted = run(repository.insert_assignment({"volunteer_id": "u1"}))
    assert isinstance(inserted, str)


def test_update_assignment():
    repository, collection = build_repo(VolunteerTaskAssignmentRepository)
    collection.update_one.return_value.modified_count = 1

    modified = run(repository.update_assignment(obj_id_str(), {"volunteer_id": "u2"}))
    assert modified == 1


def test_delete_assignment():
    repository, collection = build_repo(VolunteerTaskAssignmentRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_assignment(obj_id_str()))
    assert deleted == 1
