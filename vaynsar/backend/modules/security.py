class SecurityModule:
    def check_cameras(self) -> dict:
        return {"status": "ok", "cameras": []}

    def enable_lockdown(self) -> dict:
        return {"status": "ok", "action": "lockdown_enabled"}
