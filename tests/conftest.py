import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_store


@pytest.fixture(autouse=True)
def _fresh_store() -> None:
    """Each test starts from an empty store and task id 1."""
    reset_store()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
