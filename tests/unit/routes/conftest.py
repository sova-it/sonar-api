import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(autouse=True)
def _clear_dependency_overrides():
    app.dependency_overrides = {}
    yield
    app.dependency_overrides = {}


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
