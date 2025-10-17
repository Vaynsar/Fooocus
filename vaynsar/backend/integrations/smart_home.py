from __future__ import annotations

from typing import Any, Dict


class HomeAssistantClient:
    def __init__(self, base_url: str, token: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token

    def call_service(self, domain: str, service: str, data: Dict[str, Any]) -> Dict[str, Any]:
        # Placeholder for Home Assistant REST API call
        return {"domain": domain, "service": service, "data": data, "result": "noop (scaffold)"}
