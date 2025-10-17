class ExternalAPIs:
    def weather(self, location: str) -> dict:
        return {"location": location, "weather": "sunny", "status": "ok"}
