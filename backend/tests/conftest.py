import pytest
from fastapi.testclient import TestClient

from app.database import get_connection, get_db, init_db
from app.main import app


@pytest.fixture()
def client(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)

    def override_get_db():
        with get_connection(db_path) as conn:
            yield conn

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
