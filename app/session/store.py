from datetime import datetime, timedelta
from threading import Lock
from typing import Dict, Optional

from app.models.contract import SessionState

_store: Dict[str, SessionState] = {}
_lock = Lock()


def get(phone: str) -> Optional[SessionState]:
    with _lock:
        return _store.get(phone)


def set(phone: str, state: SessionState) -> None:
    with _lock:
        _store[phone] = state


def delete(phone: str) -> None:
    with _lock:
        _store.pop(phone, None)


def cleanup_expired(max_age_hours: int = 24) -> int:
    cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
    with _lock:
        expired = [p for p, s in _store.items() if s.created_at < cutoff]
        for p in expired:
            del _store[p]
    return len(expired)
