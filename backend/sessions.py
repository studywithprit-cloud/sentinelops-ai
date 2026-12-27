"""Short-lived simulation data for a single-process demo."""
from collections import OrderedDict
from contextvars import ContextVar
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

CAPACITY = 128
TTL = 1800
_sessions = OrderedDict()
_lock = Lock()
current = ContextVar("simulation", default=None)


def data():
    value = current.get()
    if value is None:
        value = {}
        current.set(value)
    return value


def acquire(key):
    with _lock:
        now = monotonic()
        while _sessions and now - next(iter(_sessions.values()))[0] >= TTL:
            _sessions.popitem(last=False)
        if key in _sessions:
            _, value = _sessions.pop(key)
        else:
            key, value = token_urlsafe(32), {}
        _sessions[key] = (now, value)
        while len(_sessions) > CAPACITY:
            _sessions.popitem(last=False)
        return key, value
