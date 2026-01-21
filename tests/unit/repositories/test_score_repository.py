from repositories.score_repository import ScoreRepository

from tests.unit.repositories.utils import build_repo, obj_id_str, run, stub_find


def test_list_scores():
    repository, collection = build_repo(ScoreRepository)
    stub_find(collection, [{"_id": obj_id_str()}])

    result = run(repository.list_scores())
    assert len(result) == 1


def test_insert_score_returns_id():
    repository, collection = build_repo(ScoreRepository)
    collection.insert_one.return_value.inserted_id = obj_id_str()

    inserted = run(repository.insert_score({"score": 10}))
    assert isinstance(inserted, str)


def test_update_score_returns_modified():
    repository, collection = build_repo(ScoreRepository)
    collection.update_one.return_value.modified_count = 1

    modified = run(repository.update_score(obj_id_str(), {"score": 11}))
    assert modified == 1


def test_delete_score_returns_deleted():
    repository, collection = build_repo(ScoreRepository)
    collection.delete_one.return_value.deleted_count = 1

    deleted = run(repository.delete_score(obj_id_str()))
    assert deleted == 1
