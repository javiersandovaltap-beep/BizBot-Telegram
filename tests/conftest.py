"""Shared pytest fixtures for the test suite."""
import os
import sys
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def tmp_db(monkeypatch):
    """Provide a temporary SQLite database path.

    Patches config.DB_PATH so all database.py functions use the temp DB
    during the test. The temp file is cleaned up automatically by pytest.
    """
    # Make sure project root is on sys.path (in case pytest runs from elsewhere)
    project_root = Path(__file__).parent.parent.resolve()
    sys.path.insert(0, str(project_root))

    # Create a unique temp dir for this test
    tmpdir = tempfile.mkdtemp(prefix="pytest_bizbot_")

    # Patch config.DB_PATH BEFORE importing database module
    # The database module reads DB_PATH at function call time (not import time),
    # so we just need to patch the attribute.
    import config
    db_path = os.path.join(tmpdir, "test.db")
    monkeypatch.setattr(config, "DB_PATH", db_path)

    # If database was already imported, also patch its reference
    import database
    monkeypatch.setattr(database, "DB_PATH", db_path)

    yield db_path

    # Cleanup: temp dir will be garbage collected, but we try to remove it
    import gc
    gc.collect()
    try:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)
    except Exception:
        pass


@pytest.fixture
def initialized_db(tmp_db):
    """Provide an initialized database (init_db called) at tmp_db path."""
    from database import init_db
    init_db()
    return tmp_db
