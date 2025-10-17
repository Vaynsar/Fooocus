from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

try:  # Optional dependency during scaffold
    import ollama  # type: ignore
except Exception:  # pragma: no cover - scaffold fallback
    ollama = None  # type: ignore


class NLPEngine:
    """LLM integration with simple intent classification and entity extraction."""

    def __init__(self, model: str = "llama3") -> None:
        self.model = model
        self.conversation_history_by_session: Dict[str, List[Dict[str, str]]] = {}
        self.personality_prompt = (
            "You are VAYNSAR, an advanced AI assistant for Suryansh. "
            "You are witty, intelligent, and slightly sarcastic like JARVIS. "
            "You understand context, remember conversations, and respond with helpfulness and personality."
        )
        # Set Ollama host if provided (e.g., http://ollama:11434)
        self.ollama_host = os.getenv("OLLAMA_HOST")
        if self.ollama_host and ollama is not None:
            try:
                ollama.set_base_url(self.ollama_host)
            except Exception:
                # Non-fatal during scaffold
                pass

    # ---------------------- Public API ----------------------
    def process_input(self, text: str, session_id: str = "default") -> Dict[str, Any]:
        messages = self._build_messages(session_id=session_id, user_text=text)

        llm_response_text = self._chat(messages)

        intent, intent_detail = self.classify_intent(text)
        entities = self.extract_entities(text)

        # Track conversation, keep a bounded history for each session
        self._append_history(
            session_id,
            {"role": "user", "content": text},
        )
        self._append_history(
            session_id,
            {"role": "assistant", "content": llm_response_text},
        )

        return {
            "response": llm_response_text,
            "intent": intent,
            "intent_detail": intent_detail,
            "entities": entities,
        }

    def list_models(self) -> List[str]:
        if ollama is None:
            return []
        try:
            result = ollama.list()
            return [m["name"] for m in result.get("models", [])]
        except Exception:
            return []

    def reset_history(self, session_id: str = "default") -> None:
        self.conversation_history_by_session.pop(session_id, None)

    # ---------------------- Internals ----------------------
    def _build_messages(self, session_id: str, user_text: str) -> List[Dict[str, str]]:
        history = self.conversation_history_by_session.get(session_id, [])
        bounded_history = history[-20:]  # keep last 20 exchanges
        messages: List[Dict[str, str]] = [{"role": "system", "content": self.personality_prompt}]
        messages.extend(bounded_history)
        messages.append({"role": "user", "content": user_text})
        return messages

    def _append_history(self, session_id: str, message: Dict[str, str]) -> None:
        history = self.conversation_history_by_session.setdefault(session_id, [])
        history.append(message)
        # Trim to avoid unbounded growth
        if len(history) > 100:
            del history[: len(history) - 100]

    def _chat(self, messages: List[Dict[str, str]]) -> str:
        if ollama is None:
            # Fallback response for scaffold when Ollama not installed
            return "[LLM unavailable] I am VAYNSAR scaffold."
        try:
            result = ollama.chat(model=self.model, messages=messages)
            # Newer versions: result["message"]["content"]
            msg = result.get("message") or {}
            content = msg.get("content")
            if isinstance(content, str) and content.strip():
                return content
        except Exception as exc:
            return f"[LLM error] {exc}"
        return "[No response]"

    # ---------------------- NLP Utilities ----------------------
    def classify_intent(self, text: str) -> (str, str):
        """Return (intent_category, intent_detail)."""
        lowered = text.lower().strip()
        # Questions
        if lowered.endswith("?") or lowered.split(" ")[0] in {"who", "what", "where", "when", "why", "how"}:
            return "question", "information_request"

        # Simple command heuristics
        command_verbs = [
            "turn on", "turn off", "set", "open", "close", "play", "pause", "resume", "start", "stop",
            "enable", "disable", "increase", "decrease", "dim", "brighten", "lock", "unlock",
        ]
        for verb in command_verbs:
            if verb in lowered:
                return "command", verb.replace(" ", "_")

        return "chat", "small_talk"

    def extract_entities(self, text: str) -> Dict[str, Any]:
        entities: Dict[str, Any] = {}
        # Very naive examples
        # Numbers
        numbers = re.findall(r"\b\d+\b", text)
        if numbers:
            entities["numbers"] = [int(n) for n in numbers]
        # Time-like patterns (e.g., 7pm, 14:30)
        time_like = re.findall(r"\b(\d{1,2}:\d{2}|\d{1,2}\s?(am|pm))\b", text, flags=re.IGNORECASE)
        if time_like:
            entities["time"] = [t[0] for t in time_like]
        # Simple device keywords
        devices = []
        for name in ["lights", "heater", "ac", "fan", "music", "tv", "door", "lock"]:
            if name in text.lower():
                devices.append(name)
        if devices:
            entities["devices"] = devices
        return entities
