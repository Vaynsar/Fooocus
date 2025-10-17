class AutomationModule:
    def control_lights(self, room: str, state: str) -> dict:
        return {"status": "ok", "room": room, "state": state}
