from __future__ import annotations

import requests


def get_json(url: str, timeout: float = 10.0):
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    return resp.json()
