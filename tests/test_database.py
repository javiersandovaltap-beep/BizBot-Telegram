"""Tests for database.py covering B08 (ON CONFLICT), B12 (auto-close),
B13 (contextmanager connection closure).

Uses the tmp_db fixture from conftest.py for isolation.
"""
import os
import sys
from datetime import datetime

import pytest


# ============================================================================
# init_db tests
# ============================================================================

def test_init_db_creates_users_table(initialized_db):
    """init_db should create the users table."""
    from database import get_conn
    with get_conn() as conn:
        # sqlite_master stores table metadata
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
        ).fetchone()
    assert row is not None
    assert row[0] == "users"


def test_init_db_creates_tickets_table(initialized_db):
    """init_db should create the tickets table."""
    from database import get_conn
    with get_conn() as conn:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='tickets'"
        ).fetchone()
    assert row is not None
    assert row[0] == "tickets"


def test_init_db_is_idempotent(initialized_db):
    """Calling init_db twice should not raise."""
    from database import init_db
    init_db()  # second call, should not raise


# ============================================================================
# upsert_user tests (B08: ON CONFLICT)
# ============================================================================

def test_upsert_user_inserts_new_user(initialized_db):
    """First upsert should insert a new user."""
    from database import upsert_user, get_conn
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    with get_conn() as conn:
        row = conn.execute(
            "SELECT telegram_id, username, first_name FROM users WHERE telegram_id = 123"
        ).fetchone()
    assert row is not None
    assert row[0] == 123
    assert row[1] == "alice"
    assert row[2] == "Alice"


def test_upsert_user_updates_existing_user(initialized_db):
    """Second upsert with same telegram_id should update, not duplicate."""
    from database import upsert_user, get_conn
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    upsert_user(telegram_id=123, username="alice_new", first_name="Alice New")
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT username, first_name FROM users WHERE telegram_id = 123"
        ).fetchall()
    assert len(rows) == 1  # only one row, not two
    assert rows[0][0] == "alice_new"
    assert rows[0][1] == "Alice New"


def test_upsert_user_preserves_id(initialized_db):
    """B08: id should be preserved across upserts (ON CONFLICT, not REPLACE)."""
    from database import upsert_user, get_conn
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    with get_conn() as conn:
        row = conn.execute("SELECT id FROM users WHERE telegram_id = 123").fetchone()
    id_after_first = row[0]

    upsert_user(telegram_id=123, username="alice_v2", first_name="Alice V2")
    with get_conn() as conn:
        row = conn.execute("SELECT id FROM users WHERE telegram_id = 123").fetchone()
    id_after_second = row[0]

    assert id_after_first == id_after_second, (
        f"id changed from {id_after_first} to {id_after_second} "
        f"(INSERT OR REPLACE would do this; ON CONFLICT preserves id)"
    )


def test_upsert_user_different_telegram_ids_get_different_ids(initialized_db):
    """Different telegram_ids should get different internal ids."""
    from database import upsert_user, get_conn
    upsert_user(telegram_id=100, username="alice", first_name="Alice")
    upsert_user(telegram_id=200, username="bob", first_name="Bob")
    with get_conn() as conn:
        row_a = conn.execute("SELECT id FROM users WHERE telegram_id = 100").fetchone()
        row_b = conn.execute("SELECT id FROM users WHERE telegram_id = 200").fetchone()
    assert row_a[0] != row_b[0]


# ============================================================================
# create_ticket tests
# ============================================================================

def test_create_ticket_returns_id(initialized_db):
    """create_ticket should return the new ticket's id."""
    from database import create_ticket, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="test message")
    assert ticket_id is not None
    assert isinstance(ticket_id, int)
    assert ticket_id > 0


def test_create_ticket_ids_increment(initialized_db):
    """Multiple tickets should get incrementing ids."""
    from database import create_ticket, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    id1 = create_ticket(user_id=123, message="msg 1")
    id2 = create_ticket(user_id=123, message="msg 2")
    id3 = create_ticket(user_id=123, message="msg 3")
    assert id2 == id1 + 1
    assert id3 == id2 + 1


def test_create_ticket_stores_message(initialized_db):
    """create_ticket should store the message verbatim."""
    from database import create_ticket, get_conn, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="hello world")
    with get_conn() as conn:
        row = conn.execute(
            "SELECT message FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
    assert row[0] == "hello world"


# ============================================================================
# get_last_ticket tests
# ============================================================================

def test_get_last_ticket_returns_most_recent(initialized_db):
    """get_last_ticket should return the most recent ticket for a user."""
    from database import create_ticket, get_conn, get_last_ticket, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    # Create 3 tickets with EXPLICIT different created_at timestamps
    # (SQLite datetime('now') has 1-second resolution, so we cannot rely on
    # real-time sleeps to differentiate timestamps in tests)
    for i, msg in enumerate(["first", "second", "third"]):
        tid = create_ticket(user_id=123, message=msg)
        with get_conn() as conn:
            conn.execute(
                "UPDATE tickets SET created_at = ? WHERE id = ?",
                (f"2026-01-0{i+1} 10:00:00", tid)
            )

    ticket = get_last_ticket(user_id=123)
    assert ticket is not None
    assert ticket["mensaje"] == "third"


def test_get_last_ticket_returns_none_when_no_tickets(initialized_db):
    """get_last_ticket should return None when user has no tickets."""
    from database import get_last_ticket, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket = get_last_ticket(user_id=123)
    assert ticket is None


def test_get_last_ticket_returns_dict_with_expected_keys(initialized_db):
    """get_last_ticket should return a dict with id, mensaje, estado, fecha."""
    from database import create_ticket, get_last_ticket, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    create_ticket(user_id=123, message="test")
    ticket = get_last_ticket(user_id=123)
    assert ticket is not None
    assert "id" in ticket
    assert "mensaje" in ticket
    assert "estado" in ticket
    assert "fecha" in ticket


# ============================================================================
# get_open_tickets tests
# ============================================================================

def test_get_open_tickets_returns_only_open(initialized_db):
    """get_open_tickets should exclude closed tickets."""
    from database import close_ticket, create_ticket, get_open_tickets, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    id1 = create_ticket(user_id=123, message="open ticket")
    id2 = create_ticket(user_id=123, message="will be closed")
    close_ticket(id2)

    tickets = get_open_tickets()
    assert len(tickets) == 1
    assert tickets[0]["id"] == id1


def test_get_open_tickets_empty_when_all_closed(initialized_db):
    """get_open_tickets should return empty list when all tickets are closed."""
    from database import close_ticket, create_ticket, get_open_tickets, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    id1 = create_ticket(user_id=123, message="will be closed")
    close_ticket(id1)

    tickets = get_open_tickets()
    assert tickets == []


def test_get_open_tickets_empty_when_no_tickets(initialized_db):
    """get_open_tickets should return empty list when no tickets exist."""
    from database import get_open_tickets
    tickets = get_open_tickets()
    assert tickets == []


# ============================================================================
# close_ticket tests
# ============================================================================

def test_close_ticket_changes_status(initialized_db):
    """close_ticket should change status from 'abierto' to 'cerrado'."""
    from database import close_ticket, create_ticket, get_conn, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="to close")
    close_ticket(ticket_id)
    with get_conn() as conn:
        row = conn.execute("SELECT status FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    assert row[0] == "cerrado"


def test_close_ticket_updates_timestamp(initialized_db):
    """close_ticket should update updated_at to current time."""
    from database import close_ticket, create_ticket, get_conn, upsert_user
    import time
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="to close")
    # Get original updated_at
    with get_conn() as conn:
        orig = conn.execute("SELECT updated_at FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    time.sleep(1.1)  # ensure timestamp changes (SQLite datetime resolution is 1 second)
    close_ticket(ticket_id)
    with get_conn() as conn:
        new = conn.execute("SELECT updated_at FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    assert orig[0] != new[0], f"updated_at should change (orig={orig[0]}, new={new[0]})"


# ============================================================================
# auto_close_old_tickets tests (B12)
# ============================================================================

def test_auto_close_zero_days_is_noop(initialized_db):
    """auto_close_old_tickets(0) should close 0 tickets."""
    from database import auto_close_old_tickets, create_ticket, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    create_ticket(user_id=123, message="recent ticket")
    closed = auto_close_old_tickets(0)
    assert closed == 0


def test_auto_close_closes_old_tickets(initialized_db):
    """auto_close_old_tickets should close tickets older than threshold."""
    from database import auto_close_old_tickets, create_ticket, get_conn, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="old ticket")
    # Manually age the ticket to 30 days ago
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET created_at = datetime('now', '-30 days') WHERE id = ?",
            (ticket_id,)
        )
    closed = auto_close_old_tickets(7)  # threshold 7 days, ticket is 30 days old
    assert closed == 1


def test_auto_close_keeps_recent_tickets(initialized_db):
    """auto_close_old_tickets should NOT close tickets younger than threshold."""
    from database import auto_close_old_tickets, create_ticket, get_conn, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="recent ticket")
    # Age to 5 days ago (younger than 7-day threshold)
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET created_at = datetime('now', '-5 days') WHERE id = ?",
            (ticket_id,)
        )
    closed = auto_close_old_tickets(7)
    assert closed == 0


def test_auto_close_sets_cerrado_auto_status(initialized_db):
    """B12: auto-closed tickets should have status 'cerrado-auto', not 'cerrado'."""
    from database import auto_close_old_tickets, create_ticket, get_conn, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    ticket_id = create_ticket(user_id=123, message="old ticket")
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET created_at = datetime('now', '-30 days') WHERE id = ?",
            (ticket_id,)
        )
    auto_close_old_tickets(7)
    with get_conn() as conn:
        row = conn.execute("SELECT status FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    assert row[0] == "cerrado-auto", (
        f"expected 'cerrado-auto', got '{row[0]}' "
        f"(should be distinct from manual 'cerrado')"
    )


def test_auto_close_returns_count(initialized_db):
    """auto_close_old_tickets should return the number of tickets closed."""
    from database import auto_close_old_tickets, create_ticket, get_conn, upsert_user
    upsert_user(telegram_id=123, username="alice", first_name="Alice")
    # Create 3 old tickets + 2 recent ones
    for i in range(3):
        tid = create_ticket(user_id=123, message=f"old {i}")
        with get_conn() as conn:
            conn.execute(
                "UPDATE tickets SET created_at = datetime('now', '-30 days') WHERE id = ?",
                (tid,)
            )
    for i in range(2):
        create_ticket(user_id=123, message=f"recent {i}")

    closed = auto_close_old_tickets(7)
    assert closed == 3


# ============================================================================
# get_conn context manager tests (B13)
# ============================================================================

def test_get_conn_is_context_manager(initialized_db):
    """B13: get_conn() should return an object with __enter__ and __exit__."""
    from database import get_conn
    cm = get_conn()
    assert hasattr(cm, "__enter__")
    assert hasattr(cm, "__exit__")


def test_get_conn_closes_connection_after_with(initialized_db):
    """B13: connection should be closed after `with get_conn() as conn:` exits.

    Verifies that the file is not locked after the with block (the original
    bug L17 caused WinError 32 on Windows).
    """
    from database import get_conn
    with get_conn() as conn:
        conn.execute("SELECT 1").fetchone()
    # After the with block, the connection should be closed.
    # We verify by checking that conn.close() is safe to call again (idempotent).
    # Note: sqlite3.Connection.close() is idempotent.
    # A better test: try to use the connection, expect ProgrammingError.
    import sqlite3
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT 1")


def test_get_conn_commits_on_success(initialized_db):
    """B13: changes should be committed on normal exit from with block."""
    from database import get_conn
    # Insert a row inside a with block
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO users (telegram_id, username, first_name) VALUES (?, ?, ?)",
            (999, "commit_test", "Commit Test")
        )
    # Open a NEW connection and verify the row exists
    with get_conn() as conn:
        row = conn.execute(
            "SELECT username FROM users WHERE telegram_id = 999"
        ).fetchone()
    assert row is not None
    assert row[0] == "commit_test"


def test_get_conn_rolls_back_on_exception(initialized_db):
    """B13: changes should be rolled back when with block raises."""
    from database import get_conn
    # Insert a row inside a with block, but raise before exiting
    with pytest.raises(ValueError, match="simulated"):
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO users (telegram_id, username, first_name) VALUES (?, ?, ?)",
                (888, "rollback_test", "Rollback Test")
            )
            raise ValueError("simulated error")
    # Open a NEW connection and verify the row was NOT persisted
    with get_conn() as conn:
        row = conn.execute(
            "SELECT username FROM users WHERE telegram_id = 888"
        ).fetchone()
    assert row is None, "data should not persist after exception (rollback failed)"


def test_get_conn_does_not_leak_connections(initialized_db):
    """B13: many sequential with blocks should not leak connections."""
    from database import get_conn
    for _ in range(50):
        with get_conn() as conn:
            conn.execute("SELECT 1").fetchone()
    # If connections were leaking, we'd have ~50 open sqlite handles.
    # sqlite3 has a default limit but it's high; this test mainly ensures
    # no exception is raised after 50 sequential uses.
