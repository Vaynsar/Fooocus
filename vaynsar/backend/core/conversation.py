from typing import Dict, Any, List, Optional


class ConversationManager:
    def __init__(self) -> None:
        self.sessions: Dict[str, List[Dict[str, str]]] = {}
        self.user_preferences: Dict[str, Dict[str, Any]] = {}

    def _get_session(self, session_id: str) -> List[Dict[str, str]]:
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        return self.sessions[session_id]

    def add_user_message(self, session_id: str, text: str) -> None:
        self._get_session(session_id).append({"role": "user", "content": text})

    def add_assistant_message(self, session_id: str, text: str) -> None:
        self._get_session(session_id).append({"role": "assistant", "content": text})

    def get_context(self, session_id: str, limit: int = 20) -> List[Dict[str, str]]:
        history = self._get_session(session_id)
        return history[-limit:]

    def store_preference(self, user_id: str, key: str, value: Any) -> None:
        self.user_preferences.setdefault(user_id, {})[key] = value

    def get_preference(self, user_id: str, key: str, default: Any | None = None) -> Any | None:
        return self.user_preferences.get(user_id, {}).get(key, default)

    def should_clarify(self, text: str) -> bool:
        return len(text.strip()) == 0

    def generate_clarifying_question(self, text: str) -> str:
        return "Could you clarify what you mean?"
