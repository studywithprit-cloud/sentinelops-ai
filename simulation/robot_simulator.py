"""Simulates a single robot in discrete time steps."""

import random
from copy import deepcopy
from datetime import datetime, timezone


def simulate_step(state: dict) -> tuple[dict, dict | None]:
    """
    Simulate one time step. If status is ACTIVE, advance position.
    May emit an obstacle event with low probability.
    Returns (updated_state, event_or_none).
    """
    updated = deepcopy(state)

    is_active = updated.get("status") == "ACTIVE"
    if is_active:
        pos = dict(updated.get("position", {}))
        pos["x"] = pos.get("x", 0) + 1
        updated["position"] = pos

    event = None
    # Idle/stopped robots must not discover obstacles or be transitioned by
    # events from a task they are not running.
    if is_active and random.random() < 0.1:
        event = {
            "event_type": "OBSTACLE_DETECTED",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "details": {"message": "obstacle detected"},
        }

    return updated, event
