import sqlite3
import os
from contextlib import contextmanager
from datetime import datetime
from config import DB_PATH


@contextmanager
def get_conn():
    """Yield a SQLite connection that is ALWAYS closed on exit.

    Replicates sqlite3.Connection.__exit__ behavior (commit on success,
    rollback on exception) AND adds explicit conn.close() in finally.
    This is the proper fix for L17 (sqlite3's __exit__ does NOT close
    the connection, leading to file handle leaks on Windows).
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE NOT NULL,
                username    TEXT,
                first_name  TEXT,
                joined_at   TEXT DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS tickets (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                message     TEXT NOT NULL,
                status      TEXT DEFAULT 'abierto',
                created_at  TEXT DEFAULT (datetime('now')),
                updated_at  TEXT DEFAULT (datetime('now'))
            );
        """)


def upsert_user(telegram_id: int, username: str, first_name: str):
    """Insert or update a user by telegram_id.

    Uses ON CONFLICT(telegram_id) DO UPDATE to preserve the original
    row id when the user already exists. INSERT OR REPLACE would
    delete and re-insert the row, assigning a new auto-increment id
    and breaking any foreign key references to users.id.
    """
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO users (telegram_id, username, first_name)
               VALUES (?, ?, ?)
               ON CONFLICT(telegram_id) DO UPDATE SET
                   username   = excluded.username,
                   first_name = excluded.first_name""",
            (telegram_id, username, first_name)
        )


def create_ticket(user_id: int, message: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tickets (user_id, message) VALUES (?, ?)",
            (user_id, message)
        )
        return cur.lastrowid


def get_last_ticket(user_id: int) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """SELECT id, message, status, created_at FROM tickets
               WHERE user_id = ? ORDER BY created_at DESC LIMIT 1""",
            (user_id,)
        ).fetchone()
    if row:
        return {"id": row[0], "mensaje": row[1], "estado": row[2], "fecha": row[3]}
    return None


def get_open_tickets() -> list:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, user_id, message, created_at FROM tickets WHERE status = 'abierto'"
        ).fetchall()
    return [{"id": r[0], "user_id": r[1], "mensaje": r[2], "fecha": r[3]} for r in rows]


def close_ticket(ticket_id: int):
    with get_conn() as conn:
        conn.execute(
            "UPDATE tickets SET status = 'cerrado', updated_at = datetime('now') WHERE id = ?",
            (ticket_id,)
        )


def auto_close_old_tickets(days: int) -> int:
    """Auto-close tickets that have been 'abierto' for more than `days` days.

    Sets status to 'cerrado-auto' (distinct from manual 'cerrado') so
    that operators can distinguish auto-closed tickets from admin-closed
    ones in the database.

    Returns the number of tickets auto-closed.
    """
    if days <= 0:
        return 0
    with get_conn() as conn:
        cur = conn.execute(
            """UPDATE tickets
               SET status = 'cerrado-auto', updated_at = datetime('now')
               WHERE status = 'abierto'
                 AND created_at < datetime('now', ?)""",
            (f"-{days} days",)
        )
        return cur.rowcount
