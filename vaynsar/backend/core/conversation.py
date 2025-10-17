from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class SessionState:
    messages: List[Dict[str, str]] = field(default_factory=list)
    preferences: Dict[str, str] = field(default_factory=dict)
    topics: List[str] = field(default_factory=list)


class ConversationManager:
    """In-memory conversation context manager.

    For production, back with Redis or a database for persistence.
    """

    def __init__(self) -> None:
        self._sessions: Dict[str, SessionState] = {}

    def ensure_session(self, session_id: str) -> None:
        self._sessions.setdefault(session_id, SessionState())

    def add_message(self, session_id: str, role: str, content: str) -> None:
        self.ensure_session(session_id)
        self._sessions[session_id].messages.append({"role": role, "content": content})
        # Optionally update topics/threading here

    def get_context(self, session_id: str) -> List[Dict[str, str]]:
        self.ensure_session(session_id)
        return list(self._sessions[session_id].messages)

    def set_preference(self, session_id: str, key: str, value: str) -> None:
        self.ensure_session(session_id)
        self._sessions[session_id].preferences[key] = value

    def get_preference(self, session_id: str, key: str) -> Optional[str]:
        self.ensure_session(session_id)
        return self._sessions[session_id].preferences.get(key)

    def reset(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)
