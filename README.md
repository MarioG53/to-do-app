# Neon Tasks

A to-do list app split into two parts:

- **backend/** — FastAPI + raw `sqlite3` (no ORM) API.
- **frontend/** — Streamlit control panel (dark, neon theme) that talks to the API via `requests`.

## Backend

```bash
cd backend
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
./.venv/bin/python -m pytest        # run tests
./.venv/bin/uvicorn app.main:app --reload --port 8000
```

Endpoints:

| Method | Path              | Description                              |
|--------|-------------------|-------------------------------------------|
| GET    | `/api/all`        | List tasks, optional `?status=pending|done` |
| GET    | `/api/all/{id}`   | Task detail                               |
| POST   | `/api/all`        | Create task (`title`, optional `description`) |
| PATCH  | `/api/all/{id}`   | Update any of `title` / `description` / `status` |
| DELETE | `/api/all/{id}`   | Delete task                               |

## Frontend

```bash
cd frontend
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
./.venv/bin/streamlit run app.py
```

Set `TODO_API_URL` (defaults to `http://localhost:8000`) if the backend runs elsewhere, or change it from the sidebar.
