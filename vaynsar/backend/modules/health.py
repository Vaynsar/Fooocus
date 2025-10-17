class HealthModule:
    def get_metrics(self) -> dict:
        return {"status": "ok", "metrics": {}}
