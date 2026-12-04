"""Shared pytest fixtures.

Milestone 2 adds a `db` fixture that runs each test inside a transaction on a
test database and rolls it back afterwards, so tests never touch real data.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
