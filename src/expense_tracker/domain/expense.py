"""Expense entity with its validation rules."""

import datetime as dt
from dataclasses import dataclass
from decimal import Decimal

from expense_tracker.domain.business_rules import MAX_EXPENSE_AMOUNT
from expense_tracker.domain.category import Category
from expense_tracker.domain.errors import (
    AmountExceedsMaximumError,
    FutureDateError,
    InvalidAmountError,
    InvalidCategoryError,
)
from expense_tracker.domain.money import to_money


@dataclass(frozen=True)
class Expense:
    amount: Decimal
    category: Category
    date: dt.date
    description: str
    id: int | None = None

    def __post_init__(self) -> None:
        amount = to_money(self.amount)
        if amount <= 0:
            raise InvalidAmountError("El monto debe ser mayor que cero.")
        if amount > MAX_EXPENSE_AMOUNT:
            raise AmountExceedsMaximumError(
                f"El monto no puede superar el máximo por gasto "
                f"({MAX_EXPENSE_AMOUNT} Bs)."
            )
        if not isinstance(self.category, Category):
            raise InvalidCategoryError("La categoría no es válida.")
        if self.date > dt.date.today():
            raise FutureDateError("La fecha del gasto no puede ser futura.")
        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "description", self.description.strip())
