import threading

_guard = threading.Lock()
_locks: dict[str, threading.Lock] = {}


def lock_for(key: str) -> threading.Lock:
    with _guard:
        lock = _locks.get(key)
        if lock is None:
            lock = threading.Lock()
            _locks[key] = lock
        return lock
