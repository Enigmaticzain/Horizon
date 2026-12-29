import atexit
import os
import shutil
import tempfile

import pytest
from fastapi.testclient import TestClient

_TEST_ROOT = tempfile.mkdtemp(prefix="horizon-api-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_ROOT}/test.db"
os.environ["STORAGE_DIR"] = f"{_TEST_ROOT}/storage"
os.environ["SECRET_KEY"] = "pytest-only-secret-0123456789abcdef0123456789"
os.environ["MAX_UPLOAD_MB"] = "2"

from app.main import app  # noqa: E402
from app.rate_limit import _attempts  # noqa: E402


def _cleanup():
    shutil.rmtree(_TEST_ROOT, ignore_errors=True)


atexit.register(_cleanup)


@pytest.fixture()
def client():
    _attempts.clear()
    with TestClient(app) as test_client:
        yield test_client


def register(client: TestClient, username: str):
    response = client.post("/api/auth/register", json={
        "email": f"{username}@example.com", "username": username,
        "password": "test-password-123", "display_name": username.title(),
    })
    assert response.status_code == 201, response.text
    body = response.json()
    return body["token"], {"Authorization": f"Bearer {body['token']}"}
