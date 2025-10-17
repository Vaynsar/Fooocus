class SmartHomeIntegration:
    def set_light(self, entity_id: str, state: str) -> dict:
        return {"entity_id": entity_id, "state": state, "status": "ok"}
