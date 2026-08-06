"""Streamlit control panel for the To-Do List API."""
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests
import streamlit as st

import api_client as api
from dragboard import drag_board

DEFAULT_API_URL = os.environ.get("TODO_API_URL", "http://localhost:8000")

NEON_YELLOW = "#CCFF00"
NEON_PINK = "#FCB7C2"
NEON_CYAN = "#00FFFF"
BG = "#0B0F19"
SURFACE = "#131826"
SURFACE_2 = "#1A2032"
TEXT = "#E6E8EF"
TEXT_MUTED = "#8B93A7"

STATUS_ORDER = ["new", "pending", "done"]
STATUS_LABEL = {"new": "New", "pending": "Pending", "done": "Completed"}
STATUS_COLOR = {"new": NEON_PINK, "pending": NEON_CYAN, "done": NEON_YELLOW}

PRIORITY_ORDER = ["low", "medium", "high"]
PRIORITY_LABEL = {"low": "Low", "medium": "Med", "high": "High"}
PRIORITY_COLOR = {"low": TEXT_MUTED, "medium": NEON_CYAN, "high": NEON_PINK}

FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Oswald:wght@400&family=Roboto+Condensed:wght@400;600;700&display=swap');"
)

st.set_page_config(page_title="To Do List", layout="wide")

st.markdown(
    f"""
    <style>
    {FONT_IMPORT}
    .stApp, .stApp button, .stApp input, .stApp textarea, .stApp select {{
        font-family: 'Roboto Condensed', sans-serif;
    }}
    .stApp {{
        background:
            radial-gradient(circle at 15% 0%, rgba(0,255,255,0.06), transparent 40%),
            radial-gradient(circle at 85% 15%, rgba(204,255,0,0.05), transparent 45%),
            {BG};
    }}
    h1, h2, h3 {{
        color: {TEXT} !important;
        letter-spacing: 0.02em;
    }}
    .app-title {{
        font-family: 'Oswald', sans-serif;
        font-size: 2.1rem;
        font-weight: 400;
        color: {TEXT};
        margin-bottom: 0;
        text-shadow: 0 0 18px rgba(204,255,0,0.35);
    }}
    .app-subtitle {{
        color: {TEXT_MUTED};
        margin-top: 0.1rem;
        margin-bottom: 1.4rem;
        font-size: 0.95rem;
    }}
    div[data-testid="stMetric"] {{
        background: {SURFACE};
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 14px 18px 8px 18px;
    }}
    .stat-total div[data-testid="stMetricValue"] {{ color: {TEXT}; }}
    .stat-new div[data-testid="stMetricValue"] {{ color: {NEON_PINK}; }}
    .stat-pending div[data-testid="stMetricValue"] {{ color: {NEON_CYAN}; }}
    .stat-done div[data-testid="stMetricValue"] {{ color: {NEON_YELLOW}; }}
    div[data-testid="stVerticalBlock"] {{
        gap: 0.4rem !important;
    }}
    div[class*="st-key-task_"] {{
        background: {SURFACE};
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 10px;
        padding: 8px 16px 11px 16px;
        margin-bottom: 8px;
        text-align: left;
        box-sizing: border-box;
        transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
    }}
    div[class*="st-key-task_"]:hover {{
        transform: translateY(-3px) scale(1.01);
        box-shadow: 0 10px 24px rgba(0,0,0,0.35);
        border-color: rgba(255,255,255,0.16);
    }}
    div[class*="st-key-task_"] * {{
        text-align: left;
    }}
    .task-title {{
        font-family: 'Oswald', sans-serif;
        font-size: 1.05rem;
        color: {TEXT};
        margin-top: 3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .task-title.done {{
        text-decoration: line-through;
        color: {TEXT_MUTED};
    }}
    .task-desc {{
        color: {TEXT_MUTED};
        font-size: 0.85rem;
        margin-top: 3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .badge {{
        display: inline-block;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        border: 1px solid var(--accent);
        color: var(--accent);
        background: color-mix(in srgb, var(--accent) 12%, transparent);
    }}
    .pill {{
        display: inline-block;
        padding: 1px 8px;
        border-radius: 999px;
        font-size: 0.68rem;
        background: rgba(255,255,255,0.06);
        color: {TEXT_MUTED};
        margin-left: 6px;
    }}
    .pill.priority {{
        font-weight: 700;
        text-transform: uppercase;
        background: transparent;
    }}
    .task-meta {{
        color: {TEXT_MUTED};
        font-size: 0.72rem;
        margin-top: 3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    div[class*="st-key-task_"] > div[data-testid="stElementContainer"] {{
        padding-bottom: 10px;
    }}
    div[class*="st-key-task_"] div[data-testid="stHorizontalBlock"] {{
        gap: 0.2rem;
        justify-content: flex-start;
        margin-top: 7px !important;
        flex-shrink: 0;
    }}
    div[class*="st-key-task_"] div[data-testid="stColumn"] {{
        width: fit-content !important;
        flex: 0 0 auto !important;
        min-width: 0 !important;
    }}
    div[class*="st-key-task_"] .stButton>button,
    div[class*="st-key-task_"] button[data-testid^="stBaseButton"] {{
        padding: 0.15rem 0.28rem !important;
        font-size: 0.46rem !important;
        line-height: 1 !important;
        height: auto !important;
        min-height: 0 !important;
    }}
    .stButton>button {{
        border-radius: 8px;
        border: 1px solid rgba(255,255,255,0.12);
        background: {SURFACE_2};
        color: {TEXT};
    }}
    .stButton>button:hover {{
        border-color: {NEON_PINK};
        color: {NEON_PINK};
    }}
    .stFormSubmitButton>button {{
        background: {NEON_YELLOW} !important;
        color: #0B0F19 !important;
        font-weight: 700;
        border: none !important;
    }}
    div[data-testid="stDialog"] > div {{
        align-items: center !important;
    }}
    div[class*="st-key-switch_view_"] {{
        margin-bottom: 0 !important;
    }}
    div[data-testid="stColumn"]:has(div[class*="st-key-switch_view_"]) {{
        flex: 0 0 auto !important;
        width: auto !important;
        min-width: 0 !important;
    }}
    div[class*="st-key-switch_view_"] button {{
        background: transparent !important;
        border: none !important;
        border-bottom: 2px solid transparent !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        color: {TEXT_MUTED} !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 4px 4px 10px 4px !important;
    }}
    div[class*="st-key-switch_view_"] button:hover {{
        color: {NEON_PINK} !important;
        border-color: transparent !important;
    }}
    div[class*="st-key-switch_view_"] button[data-testid="stBaseButton-primary"] {{
        color: {TEXT} !important;
        border-bottom: 2px solid {NEON_YELLOW} !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-switch_view_"]) {{
        border-bottom: 1px solid rgba(255,255,255,0.1);
        gap: 0.5rem !important;
    }}
    .eyebrow {{
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: {NEON_CYAN};
        margin-bottom: 2px;
    }}
    .section-heading {{
        font-family: 'Oswald', sans-serif;
        font-size: 1.6rem;
        font-weight: 400;
        color: {TEXT};
        margin-bottom: 10px;
    }}
    .progress-track {{
        width: 100%;
        max-width: 320px;
        height: 6px;
        background: {SURFACE_2};
        border-radius: 999px;
        overflow: hidden;
        margin-bottom: 4px;
    }}
    .progress-fill {{
        height: 100%;
        background: linear-gradient(90deg, {NEON_CYAN}, {NEON_YELLOW});
        border-radius: 999px;
    }}
    .progress-label {{
        font-size: 0.75rem;
        color: {TEXT_MUTED};
        margin-bottom: 18px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if "api_url" not in st.session_state:
    st.session_state.api_url = DEFAULT_API_URL
if "detail_task_id" not in st.session_state:
    st.session_state.detail_task_id = None
if "detail_mode" not in st.session_state:
    st.session_state.detail_mode = "view"
if "last_board_nonce" not in st.session_state:
    st.session_state.last_board_nonce = None

with st.sidebar:
    with st.expander("Connection", expanded=False):
        st.session_state.api_url = st.text_input("API base URL", value=st.session_state.api_url)
        if st.button("Refresh", use_container_width=True):
            st.rerun()

st.markdown('<div class="app-title">TO DO LIST</div>', unsafe_allow_html=True)
st.markdown('<div class="app-subtitle">Task control panel</div>', unsafe_allow_html=True)


def fetch_tasks() -> List[Dict[str, Any]]:
    try:
        return api.list_tasks(st.session_state.api_url)
    except requests.exceptions.RequestException:
        st.error(
            f"Can't reach the API at `{st.session_state.api_url}`. "
            "Make sure the FastAPI backend is running."
        )
        st.stop()
    except api.ApiError as exc:
        st.error(f"API error: {exc}")
        st.stop()


def format_timestamp(raw: str) -> str:
    try:
        return datetime.fromisoformat(raw).astimezone().strftime("%b %d, %H:%M")
    except ValueError:
        return raw


def date_line(task: Dict[str, Any]) -> str:
    if task["status"] == "new":
        return f"Created {format_timestamp(task['created_at'])}"
    return f"Updated {format_timestamp(task['updated_at'])}"


def open_task_detail(task_id: int, mode: str = "view") -> None:
    st.session_state.detail_task_id = task_id
    st.session_state.detail_mode = mode


def close_task_detail() -> None:
    st.session_state.detail_task_id = None
    st.session_state.detail_mode = "view"


def render_task_card(task: Dict[str, Any], view: str) -> None:
    status = task["status"]
    accent = STATUS_COLOR[status]
    title_class = "task-title done" if status == "done" else "task-title"
    desc_html = (
        f'<div class="task-desc">{task["description"]}</div>' if task["description"] else ""
    )
    tag_html = f'<span class="pill">{task["tag"]}</span>' if task["tag"] else ""
    prio_color = PRIORITY_COLOR[task["priority"]]
    prio_html = (
        f'<span class="pill priority" style="color: {prio_color};">'
        f'{PRIORITY_LABEL[task["priority"]]}</span>'
    )
    card_key = f"task_{view}_{task['id']}"

    st.markdown(
        f'<style>div[class~="st-key-{card_key}"] {{ border-left: 4px solid {accent}; }}</style>',
        unsafe_allow_html=True,
    )
    with st.container(key=card_key):
        st.markdown(
            f"""
            <span class="badge" style="--accent: {accent};">{STATUS_LABEL[status]}</span>
            {tag_html}{prio_html}
            <div class="{title_class}">{task['title']}</div>
            {desc_html}<div class="task-meta">{date_line(task)}</div>
            """,
            unsafe_allow_html=True,
        )
        actions = []
        if status == "new":
            actions.append(("play_arrow", "start", "Move to pending", "pending"))
        elif status == "pending":
            actions.append(("check", "complete", "Mark as completed", "done"))
        actions.append(("edit", "edit", "Edit task", "__edit__"))
        actions.append(("delete", "delete", "Delete task", None))

        btn_cols = st.columns([1] * len(actions) + [8])
        for i, (icon, action_name, help_text, new_status) in enumerate(actions):
            with btn_cols[i]:
                if st.button(
                    "",
                    icon=f":material/{icon}:",
                    key=f"{action_name}_{view}_{task['id']}",
                    help=help_text,
                ):
                    if new_status == "__edit__":
                        open_task_detail(task["id"], mode="edit")
                        st.rerun()
                    elif new_status is None:
                        try:
                            api.delete_task(st.session_state.api_url, task["id"])
                            st.rerun()
                        except api.ApiError as exc:
                            st.error(f"Could not delete task: {exc}")
                    else:
                        try:
                            api.update_task(
                                st.session_state.api_url, task["id"], status=new_status
                            )
                            st.rerun()
                        except api.ApiError as exc:
                            st.error(f"Could not update task: {exc}")


@st.dialog("Task", on_dismiss=close_task_detail)
def task_detail_dialog(task: Dict[str, Any]) -> None:
    mode = st.session_state.detail_mode
    status = task["status"]
    accent = STATUS_COLOR[status]

    if mode == "edit":
        with st.form("edit_task_form"):
            title = st.text_input("Title", value=task["title"])
            description = st.text_area(
                "Description", value=task["description"] or "", height=100
            )
            col_a, col_b = st.columns(2)
            with col_a:
                tag = st.text_input("Tag", value=task["tag"] or "")
            with col_b:
                priority = st.selectbox(
                    "Priority",
                    PRIORITY_ORDER,
                    index=PRIORITY_ORDER.index(task["priority"]),
                    format_func=lambda p: PRIORITY_LABEL[p],
                )
            save_col, cancel_col = st.columns(2)
            with save_col:
                save = st.form_submit_button(
                    "Save", icon=":material/check:", use_container_width=True
                )
            with cancel_col:
                cancel = st.form_submit_button(
                    "Cancel", icon=":material/close:", use_container_width=True
                )
        if save:
            if not title.strip():
                st.warning("Title is required.")
            else:
                try:
                    api.update_task(
                        st.session_state.api_url,
                        task["id"],
                        title=title,
                        description=description or None,
                        tag=tag or None,
                        priority=priority,
                    )
                    close_task_detail()
                    st.rerun()
                except api.ApiError as exc:
                    st.error(f"Could not save: {exc}")
        if cancel:
            close_task_detail()
            st.rerun()
        return

    tag_html = f'<span class="pill">{task["tag"]}</span>' if task["tag"] else ""
    prio_color = PRIORITY_COLOR[task["priority"]]
    prio_html = (
        f'<span class="pill priority" style="color: {prio_color};">'
        f'{PRIORITY_LABEL[task["priority"]]} priority</span>'
    )
    desc_html = (
        f'<div class="task-desc" style="white-space:normal; margin-top:10px;">'
        f'{task["description"]}</div>'
        if task["description"]
        else ""
    )
    st.markdown(
        f"""
        <span class="badge" style="--accent: {accent};">{STATUS_LABEL[status]}</span>
        {tag_html}{prio_html}
        <div class="task-title" style="font-size: 1.3rem; margin-top: 10px;">{task['title']}</div>
        {desc_html}
        <div class="task-meta" style="margin-top: 10px; margin-bottom: 20px; white-space: normal;">
            Created {format_timestamp(task['created_at'])} &middot;
            Updated {format_timestamp(task['updated_at'])}
        </div>
        """,
        unsafe_allow_html=True,
    )

    actions = []
    if status == "new":
        actions.append(("play_arrow", "Start", "pending"))
    elif status == "pending":
        actions.append(("check", "Complete", "done"))
    actions.append(("edit", "Edit", "__edit__"))
    actions.append(("delete", "Delete", None))

    btn_cols = st.columns(len(actions))
    for col, (icon, label, new_status) in zip(btn_cols, actions):
        with col:
            if st.button(
                label,
                icon=f":material/{icon}:",
                key=f"detail_action_{label}",
                use_container_width=True,
            ):
                if new_status == "__edit__":
                    st.session_state.detail_mode = "edit"
                    st.rerun()
                elif new_status is None:
                    try:
                        api.delete_task(st.session_state.api_url, task["id"])
                        close_task_detail()
                        st.rerun()
                    except api.ApiError as exc:
                        st.error(f"Could not delete task: {exc}")
                else:
                    try:
                        api.update_task(st.session_state.api_url, task["id"], status=new_status)
                        close_task_detail()
                        st.rerun()
                    except api.ApiError as exc:
                        st.error(f"Could not update task: {exc}")


tasks = fetch_tasks()
total = len(tasks)
new_count = sum(1 for t in tasks if t["status"] == "new")
pending_count = sum(1 for t in tasks if t["status"] == "pending")
done_count = sum(1 for t in tasks if t["status"] == "done")

with st.expander("+ New task", expanded=(total == 0)):
    with st.form("new_task_form", clear_on_submit=True):
        new_title = st.text_input("Title")
        new_description = st.text_area("Description (optional)", height=80)
        col_a, col_b = st.columns(2)
        with col_a:
            new_tag = st.text_input("Tag (optional)")
        with col_b:
            new_priority = st.selectbox(
                "Priority", PRIORITY_ORDER, index=1, format_func=lambda p: PRIORITY_LABEL[p]
            )
        submitted = st.form_submit_button("Create")
        if submitted:
            if not new_title.strip():
                st.warning("Title is required.")
            else:
                try:
                    api.create_task(
                        st.session_state.api_url,
                        new_title,
                        new_description or None,
                        new_tag or None,
                        new_priority,
                    )
                    st.rerun()
                except api.ApiError as exc:
                    st.error(f"Could not create task: {exc}")

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown('<div class="stat-total">', unsafe_allow_html=True)
    st.metric("Total", total)
    st.markdown("</div>", unsafe_allow_html=True)
with c2:
    st.markdown('<div class="stat-new">', unsafe_allow_html=True)
    st.metric("New", new_count)
    st.markdown("</div>", unsafe_allow_html=True)
with c3:
    st.markdown('<div class="stat-pending">', unsafe_allow_html=True)
    st.metric("Pending", pending_count)
    st.markdown("</div>", unsafe_allow_html=True)
with c4:
    st.markdown('<div class="stat-done">', unsafe_allow_html=True)
    st.metric("Completed", done_count)
    st.markdown("</div>", unsafe_allow_html=True)

st.write("")
if "view" not in st.query_params:
    st.query_params["view"] = "table"
current_view = st.query_params.get("view", "table")

view_cols = st.columns([1, 1, 10])
with view_cols[0]:
    if st.button(
        "Table",
        key="switch_view_table",
        type="primary" if current_view == "table" else "secondary",
    ):
        st.query_params["view"] = "table"
        st.rerun()
with view_cols[1]:
    if st.button(
        "Board",
        key="switch_view_board",
        type="primary" if current_view == "board" else "secondary",
    ):
        st.query_params["view"] = "board"
        st.rerun()

def render_board(tasks: List[Dict[str, Any]]) -> None:
    total = len(tasks)
    done = sum(1 for t in tasks if t["status"] == "done")
    progress_pct = int(done / total * 100) if total else 0

    st.markdown(
        f"""
        <div class="eyebrow">BOARD</div>
        <div class="section-heading">My Tasks</div>
        <div class="progress-track">
            <div class="progress-fill" style="width: {progress_pct}%;"></div>
        </div>
        <div class="progress-label">{done}/{total} done</div>
        """,
        unsafe_allow_html=True,
    )

    columns_payload = [
        {
            "id": status,
            "label": STATUS_LABEL[status],
            "color": STATUS_COLOR[status],
            "tasks": [
                {
                    "id": t["id"],
                    "title": t["title"],
                    "tag": t["tag"],
                    "priorityLabel": PRIORITY_LABEL[t["priority"]],
                    "priorityColor": PRIORITY_COLOR[t["priority"]],
                }
                for t in tasks
                if t["status"] == status
            ],
        }
        for status in STATUS_ORDER
    ]

    result = drag_board(columns_payload, key="dragboard")

    if result and result.get("nonce") != st.session_state.last_board_nonce:
        st.session_state.last_board_nonce = result.get("nonce")
        action = result.get("action")
        task_id = result.get("id")
        if action == "select" and task_id is not None:
            open_task_detail(task_id, mode="view")
            st.rerun()
        elif action == "move" and task_id is not None:
            try:
                api.update_task(st.session_state.api_url, task_id, status=result.get("to"))
                st.rerun()
            except api.ApiError as exc:
                st.error(f"Could not move task: {exc}")


if current_view == "table":
    st.markdown('<div class="eyebrow">TASK LIST</div>', unsafe_allow_html=True)
    filter_choice = st.radio(
        "Filter",
        ["All", "New", "Pending", "Completed"],
        horizontal=True,
        label_visibility="collapsed",
    )
    status_filter = {"All": None, "New": "new", "Pending": "pending", "Completed": "done"}[
        filter_choice
    ]
    visible_tasks = (
        tasks if status_filter is None else [t for t in tasks if t["status"] == status_filter]
    )

    if not visible_tasks:
        st.info("No tasks to show.")

    for task in visible_tasks:
        render_task_card(task, view="table")
elif current_view == "board":
    render_board(tasks)


detail_task: Optional[Dict[str, Any]] = None
if st.session_state.detail_task_id is not None:
    detail_task = next((t for t in tasks if t["id"] == st.session_state.detail_task_id), None)
    if detail_task is None:
        close_task_detail()

if detail_task is not None:
    task_detail_dialog(detail_task)
