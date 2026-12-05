import pytest

from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.core.dependencies import get_metadata, get_storage
from app.services.storage import LocalStorage
from app.services.metadata import MetadataService

@pytest.fixture
def client(tmp_path):
    storage_dir = tmp_path / "storage"
    db_path = tmp_path / "test.db"

    storage =LocalStorage(storage_dir=storage_dir)
    metadata = MetadataService(db_path=db_path)

    app.dependency_overrides[get_storage] = lambda:storage
    app.dependency_overrides[get_metadata] = lambda: metadata

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

    