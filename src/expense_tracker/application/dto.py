"""Plain input/output objects used by the use cases."""

import datetime as dt
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class DefineBudgetInput:
    category: str
    monthly_amount: str


@dataclass(frozen=True)
class BudgetOutput:
    category: str
    monthly_amount: Decimal


@dataclass(frozen=True)
class RegisterExpenseInput:
    amount: str
    category: str
    date: dt.date
    description: str


@dataclass(frozen=True)
class ExpenseOutput:
    id: int | None
    amount: Decimal
    category: str
    date: dt.date
    description: str


@dataclass(frozen=True)
class RegisterExpenseOutput:
    expense: ExpenseOutput
    category_total: Decimal
    budget: Decimal | None
    alert: str | None  # "CERCA DEL LÍMITE", "EXCEDIDO" or None


@dataclass(frozen=True)
class ListExpensesInput:
    year: int
    month: int
    category: str | None = None


@dataclass(frozen=True)
class MonthlySummaryInput:
    year: int
    month: int


@dataclass(frozen=True)
class CategorySummary:
    category: str
    spent: Decimal
    budget: Decimal | None
    remaining: Decimal | None
    status: str


@dataclass(frozen=True)
class MonthlySummaryOutput:
    year: int
    month: int
    categories: list[CategorySummary]
