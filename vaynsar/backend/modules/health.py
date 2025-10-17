from __future__ import annotations

from typing import Any, Dict


class HealthModule:
    def get_metrics(self) -> Dict[str, Any]:
        return {"steps": 0, "sleep": {"hours": 0}}
