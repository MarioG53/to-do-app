"""FastAPI application exposing the to-do list API."""
import sqlite3
from contextlib import asynccontextmanager
from typing import AsyncIterator, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .crud import create_task, delete_task, get_all_tasks, get_task, update_task
from .database import get_db, init_db
from .models import TaskCreate, TaskOut, TaskStatus, TaskUpdate


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="To-Do List API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _row_to_task(row: sqlite3.Row) -> TaskOut:
    return TaskOut(**dict(row))


@app.get("/api/all", response_model=List[TaskOut])
def list_tasks(
    status: Optional[TaskStatus] = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> List[TaskOut]:
    rows = get_all_tasks(conn, status.value if status else None)
    return [_row_to_task(row) for row in rows]


@app.get("/api/all/{task_id}", response_model=TaskOut)
def get_task_detail(
    task_id: int, conn: sqlite3.Connection = Depends(get_db)
) -> TaskOut:
    row = get_task(conn, task_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return _row_to_task(row)


@app.post("/api/all", response_model=TaskOut, status_code=201)
def create_new_task(
    task: TaskCreate, conn: sqlite3.Connection = Depends(get_db)
) -> TaskOut:
    row = create_task(conn, task.title, task.description, task.tag, task.priority.value)
    return _row_to_task(row)


@app.patch("/api/all/{task_id}", response_model=TaskOut)
def update_existing_task(
    task_id: int, task: TaskUpdate, conn: sqlite3.Connection = Depends(get_db)
) -> TaskOut:
    fields = task.model_dump(exclude_unset=True, mode="json")
    if not fields:
        raise HTTPException(status_code=400, detail="No fields provided to update")
    row = update_task(conn, task_id, fields)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return _row_to_task(row)


@app.delete("/api/all/{task_id}", status_code=204)
def delete_existing_task(
    task_id: int, conn: sqlite3.Connection = Depends(get_db)
) -> None:
    deleted = delete_task(conn, task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
