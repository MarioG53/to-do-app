"""Hand-rolled Streamlit custom component: a draggable kanban board.

No React/npm build step - index.html hand-implements the Streamlit
bidirectional component postMessage protocol directly.
"""
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit.components.v1 as components

_COMPONENT_DIR = Path(__file__).parent / "components" / "dragboard"
_drag_board = components.declare_component("dragboard", path=str(_COMPONENT_DIR))


def drag_board(
    columns: List[Dict[str, Any]], key: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Renders draggable columns of cards.

    columns: [{"id": str, "label": str, "color": str, "tasks": [
        {"id": int, "title": str, "tag": str|None,
         "priorityLabel": str, "priorityColor": str}
    ]}]

    Returns {"action": "move", "id": int, "to": str} after a card is
    dropped into a different column, {"action": "select", "id": int}
    after a card is clicked, or None before any interaction.
    """
    return _drag_board(columns=columns, key=key, default=None)
