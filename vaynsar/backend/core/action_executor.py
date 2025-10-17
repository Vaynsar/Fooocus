from __future__ import annotations

from typing import Any, Dict

from ..modules.automation import SmartHomeModule
from ..modules.security import SecurityModule
from ..modules.research import ResearchModule
from ..modules.health import HealthModule
from ..modules.finance import FinanceModule
from ..modules.workshop import WorkshopModule


class ActionExecutor:
    def __init__(self) -> None:
        self.modules = {
            "smart_home": SmartHomeModule(),
            "security": SecurityModule(),
            "research": ResearchModule(),
            "health": HealthModule(),
            "finance": FinanceModule(),
            "workshop": WorkshopModule(),
        }

    def execute_command(self, intent: str, entities: Dict[str, Any], params: Dict[str, Any]) -> Any:
        # Placeholder routing by simple intent_detail
        # In a future phase, use a robust intent->action mapping
        if intent in {"turn_on", "turn_off", "dim", "brighten", "increase", "decrease"}:
            return self.modules["smart_home"].control_device(intent=intent, entities=entities, params=params)
        if intent in {"lock", "unlock"}:
            return self.modules["security"].door_control(intent=intent, entities=entities)
        if intent == "start":
            return {"status": "started"}
        if intent == "stop":
            return {"status": "stopped"}
        return {"status": "unmapped_intent", "intent": intent}
