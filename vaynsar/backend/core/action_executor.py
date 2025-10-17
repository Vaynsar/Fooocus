from typing import Any, Dict


class ActionExecutor:
    def __init__(self) -> None:
        # Real implementation will lazy-load modules to reduce startup time
        self.modules: Dict[str, Any] = {}

    def execute_command(self, intent: str, entities: Dict[str, Any], params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        if intent == "control_lights":
            return {"status": "ok", "detail": "Lights control stub executed"}
        if intent == "check_security":
            return {"status": "ok", "detail": "Security check stub executed"}
        if intent == "research_topic":
            topic = entities.get("topic", "unknown")
            return {"status": "ok", "detail": f"Research stub for topic: {topic}"}
        return {"status": "unknown_intent"}

    def get_status(self, system: str) -> Dict[str, Any]:
        return {"system": system, "status": "stub"}
