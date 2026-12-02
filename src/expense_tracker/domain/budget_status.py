"""Budget status evaluation (alert rules)."""

from decimal import Decimal
from enum import Enum

from expense_tracker.domain.business_rules import ALERT_THRESHOLD_PERCENT


class BudgetStatus(Enum):
    OK = "OK"
    NEAR_LIMIT = "CERCA DEL LÍMITE"
    EXCEEDED = "EXCEDIDO"
    NO_BUDGET = "SIN PRESUPUESTO"


def evaluate_budget(spent: Decimal, budget: Decimal | None) -> BudgetStatus:
    """Compare the total spent in a category against its monthly budget."""
    if budget is None:
        return BudgetStatus.NO_BUDGET
    if spent > budget:
        return BudgetStatus.EXCEEDED
    if spent * 100 >= budget * ALERT_THRESHOLD_PERCENT:
        return BudgetStatus.NEAR_LIMIT
    return BudgetStatus.OK
