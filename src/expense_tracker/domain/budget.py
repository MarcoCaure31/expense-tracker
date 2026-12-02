"""Monthly budget entity (applies to every month of a category)."""

from dataclasses import dataclass
from decimal import Decimal

from expense_tracker.domain.category import Category
from expense_tracker.domain.errors import InvalidBudgetError
from expense_tracker.domain.money import to_money


@dataclass(frozen=True)
class Budget:
    category: Category
    monthly_amount: Decimal

    def __post_init__(self) -> None:
        amount = to_money(self.monthly_amount)
        if amount <= 0:
            raise InvalidBudgetError("El presupuesto debe ser mayor que cero.")
        object.__setattr__(self, "monthly_amount", amount)
