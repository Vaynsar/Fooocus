from __future__ import annotations

from typing import Any, Dict


class SecurityModule:
    def check_cameras(self) -> Dict[str, Any]:
        return {"status": "ok", "feeds": []}

    def door_control(self, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        return {"action": intent, "result": "noop (scaffold)"}
