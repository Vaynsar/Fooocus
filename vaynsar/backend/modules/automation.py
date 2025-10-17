from __future__ import annotations

from typing import Any, Dict


class SmartHomeModule:
    def control_device(self, intent: str, entities: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        devices = entities.get("devices", ["device"]) if isinstance(entities, dict) else ["device"]
        return {
            "action": intent,
            "devices": devices,
            "result": "noop (scaffold)",
        }
