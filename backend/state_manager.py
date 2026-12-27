from .sessions import data
"""Manages a single simulated robot state in memory."""

from datetime import datetime, timezone
from copy import deepcopy

_INITIAL_STATE = {
    "id": "robot-001",
    "status": "IDLE",
    "position": {"x": 0.0, "y": 0.0},
    "current_task": None,
    "battery_level": 100.0,
    "last_updated": None,
}

def reset_state():
    state = deepcopy(_INITIAL_STATE)
    state["last_updated"] = datetime.now(timezone.utc).isoformat()
    data()["robot"] = state


def get_state():
    if "robot" not in data():
        reset_state()
    return deepcopy(data()["robot"])


def update_state(updates: dict):
    state = get_state()
    state.update(updates)
    state["last_updated"] = datetime.now(timezone.utc).isoformat()
    data()["robot"] = state
