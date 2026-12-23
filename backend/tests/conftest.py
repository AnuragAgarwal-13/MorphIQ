"""Tests always use a throwaway database, even with a production .env."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from fastapi.testclient import TestClient

_tmp = TemporaryDirectory(prefix="morphiq-tests-")
os.environ["DB_MODE"] = "sqlite"
os.environ["SQLITE_FILE"] = str(Path(_tmp.name) / "test.sqlite3")

from app.main import app
from app.core.database import engine
from scripts.run_migration import run_migration
from scripts.seed_database import seed_database


@pytest.fixture(scope="session")
def client():
    assert engine.dialect.name == "sqlite"
    assert Path(engine.url.database).parent == Path(_tmp.name)
    run_migration()
    seed_database()
    run_migration()
    seed_database()
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()
    _tmp.cleanup()
