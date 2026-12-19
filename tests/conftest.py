"""Shared test setup: every test runs against a throwaway database file,
so your real pixelpal.db is never modified by the test suite."""
import os
import tempfile
import pytest

from src import database


@pytest.fixture(autouse=True)
def temp_db(monkeypatch):
    """Point database.DB_PATH at a fresh empty file for each test."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.remove(path)  # start from nothing; get_connection() creates it
    monkeypatch.setattr(database, "DB_PATH", path)
    database.init_db()
    yield path
    if os.path.exists(path):
        os.remove(path)
