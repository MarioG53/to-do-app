"""SQLite access layer. Raw sqlite3, no ORM."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

DEFAULT_DB_PATH = str(Path(__file__).resolve().parent.parent / "data" / "todo.db")


def get_db_path() -> str:
    return os.environ.get("TODO_DB_PATH", DEFAULT_DB_PATH)


_CREATE_TASKS_TABLE = """
    CREATE TABLE tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'pending', 'done')),
        tag TEXT,
        priority TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
"""


def init_db(db_path: Optional[str] = None) -> None:
    path = db_path or get_db_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute(_CREATE_TASKS_TABLE.replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS"))
        _migrate_status_check(conn)
        _migrate_add_tag_priority(conn)
        conn.commit()


def _migrate_status_check(conn: sqlite3.Connection) -> None:
    """Older databases were created with a 2-value status CHECK; widen it to include 'new'."""
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'tasks'"
    ).fetchone()
    if row is None or "'new'" in row[0]:
        return
    conn.execute("ALTER TABLE tasks RENAME TO tasks_old")
    conn.execute(_CREATE_TASKS_TABLE)
    conn.execute(
        """
        INSERT INTO tasks (id, title, description, status, created_at, updated_at)
        SELECT id, title, description, status, created_at, updated_at FROM tasks_old
        """
    )
    conn.execute("DROP TABLE tasks_old")


def _migrate_add_tag_priority(conn: sqlite3.Connection) -> None:
    """Older databases predate the tag/priority columns; add them if missing."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(tasks)")}
    if "tag" not in columns:
        conn.execute("ALTER TABLE tasks ADD COLUMN tag TEXT")
    if "priority" not in columns:
        conn.execute(
            "ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'"
        )


@contextmanager
def get_connection(db_path: Optional[str] = None) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(db_path or get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def get_db() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency yielding a request-scoped connection."""
    with get_connection() as conn:
        yield conn
