"""
Shared pytest fixtures for the Banking System test suite.

API tests exercise the real database, so a PostgreSQL instance must be
running (see ./setup.sh). If it isn't reachable, the tests that need it
are skipped rather than failing.
"""
import psycopg2
import pytest
from fastapi.testclient import TestClient

from app.config import DATABASE_CONFIG
from app.main import app


def _database_available() -> bool:
    try:
        conn = psycopg2.connect(**DATABASE_CONFIG)
        conn.close()
        return True
    except psycopg2.OperationalError:
        return False


@pytest.fixture(scope="session")
def database_required():
    """Skip a test if PostgreSQL isn't reachable."""
    if not _database_available():
        pytest.skip(
            f"Database not reachable at {DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}. "
            "Run ./setup.sh first."
        )


@pytest.fixture
def client(database_required):
    """A TestClient with a clean accounts table before and after each test."""
    test_client = TestClient(app)
    test_client.delete("/api/v1/admin/teardown")
    yield test_client
    test_client.delete("/api/v1/admin/teardown")
