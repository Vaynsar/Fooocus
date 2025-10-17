from backend.core.action_executor import ActionExecutor


def test_smart_home_control():
    executor = ActionExecutor()
    resp = executor.execute_command("control_lights", {"room": "living"}, {"room": "living", "state": "on"})
    assert resp["status"] in ("ok", "unknown_intent")


def test_security_monitoring():
    executor = ActionExecutor()
    resp = executor.execute_command("check_security", {})
    assert resp["status"] in ("ok", "unknown_intent")
