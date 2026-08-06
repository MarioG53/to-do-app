"""Raw sqlite3 queries for the tasks table."""
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

_ALLOWED_UPDATE_FIELDS = ("title", "description", "status", "tag", "priority")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_all_tasks(conn: sqlite3.Connection, status: Optional[str] = None) -> List[sqlite3.Row]:
    if status:
        cursor = conn.execute(
            "SELECT * FROM tasks WHERE status = ? ORDER BY id", (status,)
        )
    else:
        cursor = conn.execute("SELECT * FROM tasks ORDER BY id")
    return cursor.fetchall()


def get_task(conn: sqlite3.Connection, task_id: int) -> Optional[sqlite3.Row]:
    cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    return cursor.fetchone()


def create_task(
    conn: sqlite3.Connection,
    title: str,
    description: Optional[str],
    tag: Optional[str] = None,
    priority: str = "medium",
) -> sqlite3.Row:
    now = _now()
    cursor = conn.execute(
        """
        INSERT INTO tasks (title, description, status, tag, priority, created_at, updated_at)
        VALUES (?, ?, 'new', ?, ?, ?, ?)
        """,
        (title, description, tag, priority, now, now),
    )
    conn.commit()
    row = get_task(conn, cursor.lastrowid)
    assert row is not None
    return row


def update_task(
    conn: sqlite3.Connection, task_id: int, fields: Dict[str, Any]
) -> Optional[sqlite3.Row]:
    existing = get_task(conn, task_id)
    if existing is None:
        return None

    updates = {k: v for k, v in fields.items() if k in _ALLOWED_UPDATE_FIELDS}
    if not updates:
        return existing

    set_clauses = [f"{column} = ?" for column in updates]
    values: List[Any] = list(updates.values())
    set_clauses.append("updated_at = ?")
    values.append(_now())
    values.append(task_id)

    conn.execute(
        f"UPDATE tasks SET {', '.join(set_clauses)} WHERE id = ?", values
    )
    conn.commit()
    return get_task(conn, task_id)


def delete_task(conn: sqlite3.Connection, task_id: int) -> bool:
    cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return cursor.rowcount > 0
