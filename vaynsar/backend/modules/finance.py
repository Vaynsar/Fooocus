from __future__ import annotations

from typing import Any, Dict


class FinanceModule:
    def get_portfolio(self) -> Dict[str, Any]:
        return {"positions": [], "totalValue": 0.0}
