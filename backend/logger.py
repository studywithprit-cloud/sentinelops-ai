from .sessions import data

MAX_LOG_ENTRIES = 100

def log_decision(decision: dict) -> None:
    """Append a decision to the decision log."""
    decision_logs = data().setdefault("decision", [])
    decision_logs.append(decision)
    del decision_logs[:-MAX_LOG_ENTRIES]


def log_event(event: dict) -> None:
    """Append an event to the event log."""
    event_logs = data().setdefault("event", [])
    event_logs.append(event)
    del event_logs[:-MAX_LOG_ENTRIES]


def get_decision_logs() -> list[dict]:
    """Return all decision logs."""
    return list(data().get("decision", []))


def get_event_logs() -> list[dict]:
    """Return all event logs."""
    return list(data().get("event", []))


def clear_logs() -> None:
    """Clear both decision and event logs."""
    data().pop("decision", None)
    data().pop("event", None)
