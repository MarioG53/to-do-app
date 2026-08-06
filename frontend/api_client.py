"""Thin wrapper around the To-Do List API used by the Streamlit UI."""
from typing import Any, Dict, List, Optional

import requests

TIMEOUT = 5


class ApiError(Exception):
    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


def _handle(response: requests.Response) -> Any:
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise ApiError(str(detail), response.status_code)
    if response.status_code == 204 or not response.content:
        return None
    return response.json()


def list_tasks(base_url: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {"status": status} if status else None
    response = requests.get(f"{base_url}/api/all", params=params, timeout=TIMEOUT)
    return _handle(response)


def get_task(base_url: str, task_id: int) -> Dict[str, Any]:
    response = requests.get(f"{base_url}/api/all/{task_id}", timeout=TIMEOUT)
    return _handle(response)


def create_task(
    base_url: str,
    title: str,
    description: Optional[str],
    tag: Optional[str] = None,
    priority: str = "medium",
) -> Dict[str, Any]:
    payload = {"title": title, "description": description, "tag": tag, "priority": priority}
    response = requests.post(f"{base_url}/api/all", json=payload, timeout=TIMEOUT)
    return _handle(response)


def update_task(base_url: str, task_id: int, **fields: Any) -> Dict[str, Any]:
    payload = {k: v for k, v in fields.items() if v is not None or k in ("description", "tag")}
    response = requests.patch(
        f"{base_url}/api/all/{task_id}", json=payload, timeout=TIMEOUT
    )
    return _handle(response)


def delete_task(base_url: str, task_id: int) -> None:
    response = requests.delete(f"{base_url}/api/all/{task_id}", timeout=TIMEOUT)
    return _handle(response)
