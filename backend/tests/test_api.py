"""One test per endpoint (GET /api/all, GET /api/all/{id}, POST, PATCH, DELETE)
plus a few edge cases for validation, filtering and error handling."""


def test_create_task(client):
    response = client.post("/api/all", json={"title": "Buy milk"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy milk"
    assert data["description"] is None
    assert data["status"] == "new"
    assert data["tag"] is None
    assert data["priority"] == "medium"
    assert "id" in data


def test_create_task_with_description(client):
    response = client.post(
        "/api/all", json={"title": "Buy milk", "description": "2 liters, whole"}
    )
    assert response.status_code == 201
    assert response.json()["description"] == "2 liters, whole"


def test_create_task_with_tag_and_priority(client):
    response = client.post(
        "/api/all", json={"title": "Buy milk", "tag": "Errands", "priority": "high"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["tag"] == "Errands"
    assert data["priority"] == "high"


def test_create_task_rejects_invalid_priority(client):
    response = client.post("/api/all", json={"title": "Buy milk", "priority": "urgent"})
    assert response.status_code == 422


def test_update_task_tag_and_priority(client):
    created = client.post("/api/all", json={"title": "Buy milk"}).json()
    response = client.patch(
        f"/api/all/{created['id']}", json={"tag": "Errands", "priority": "low"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["tag"] == "Errands"
    assert data["priority"] == "low"


def test_create_task_rejects_missing_title(client):
    response = client.post("/api/all", json={"description": "no title here"})
    assert response.status_code == 422


def test_create_task_rejects_blank_title(client):
    response = client.post("/api/all", json={"title": "   "})
    assert response.status_code == 422


def test_list_all_tasks(client):
    client.post("/api/all", json={"title": "Task 1"})
    client.post("/api/all", json={"title": "Task 2"})

    response = client.get("/api/all")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_tasks_filtered_by_status(client):
    client.post("/api/all", json={"title": "New task"})
    pending_task = client.post("/api/all", json={"title": "Pending task"}).json()
    client.patch(f"/api/all/{pending_task['id']}", json={"status": "pending"})
    done_task = client.post("/api/all", json={"title": "Done task"}).json()
    client.patch(f"/api/all/{done_task['id']}", json={"status": "done"})

    new = client.get("/api/all", params={"status": "new"}).json()
    pending = client.get("/api/all", params={"status": "pending"}).json()
    done = client.get("/api/all", params={"status": "done"}).json()

    assert [t["title"] for t in new] == ["New task"]
    assert [t["title"] for t in pending] == ["Pending task"]
    assert [t["title"] for t in done] == ["Done task"]


def test_list_tasks_rejects_invalid_status(client):
    response = client.get("/api/all", params={"status": "archived"})
    assert response.status_code == 422


def test_get_task_detail(client):
    created = client.post("/api/all", json={"title": "Detail me"}).json()

    response = client.get(f"/api/all/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_task_detail_not_found(client):
    response = client.get("/api/all/999999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_task_all_fields(client):
    created = client.post("/api/all", json={"title": "Old title"}).json()

    response = client.patch(
        f"/api/all/{created['id']}",
        json={"title": "New title", "description": "New description", "status": "done"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["description"] == "New description"
    assert data["status"] == "done"
    assert data["updated_at"] != created["updated_at"]


def test_update_task_partial(client):
    created = client.post(
        "/api/all", json={"title": "Keep me", "description": "Keep this too"}
    ).json()

    response = client.patch(f"/api/all/{created['id']}", json={"status": "done"})

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Keep me"
    assert data["description"] == "Keep this too"
    assert data["status"] == "done"


def test_update_task_rejects_invalid_status(client):
    created = client.post("/api/all", json={"title": "Task"}).json()
    response = client.patch(f"/api/all/{created['id']}", json={"status": "archived"})
    assert response.status_code == 422


def test_update_task_not_found(client):
    response = client.patch("/api/all/999999", json={"title": "Nope"})
    assert response.status_code == 404


def test_update_task_requires_body(client):
    created = client.post("/api/all", json={"title": "Task"}).json()
    response = client.patch(f"/api/all/{created['id']}", json={})
    assert response.status_code == 400


def test_delete_task(client):
    created = client.post("/api/all", json={"title": "Delete me"}).json()

    response = client.delete(f"/api/all/{created['id']}")
    assert response.status_code == 204

    follow_up = client.get(f"/api/all/{created['id']}")
    assert follow_up.status_code == 404


def test_delete_task_not_found(client):
    response = client.delete("/api/all/999999")
    assert response.status_code == 404
