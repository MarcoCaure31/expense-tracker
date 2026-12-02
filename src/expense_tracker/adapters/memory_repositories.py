"""In-memory repositories (used in tests and as a simple alternative)."""

from dataclasses import replace

from expense_tracker.application.repositories import (
    BudgetRepository,
    ExpenseRepository,
)
from expense_tracker.domain.budget import Budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.expense import Expense


class InMemoryExpenseRepository(ExpenseRepository):
    def __init__(self) -> None:
        self._items: list[Expense] = []
        self._next_id = 1

    def add(self, expense: Expense) -> Expense:
        saved = replace(expense, id=self._next_id)
        self._next_id += 1
        self._items.append(saved)
        return saved

    def list_by_month(
        self, year: int, month: int, category: Category | None = None
    ) -> list[Expense]:
        return [
            e
            for e in self._items
            if e.date.year == year
            and e.date.month == month
            and (category is None or e.category == category)
        ]


class InMemoryBudgetRepository(BudgetRepository):
    def __init__(self) -> None:
        self._items: dict[Category, Budget] = {}

    def save(self, budget: Budget) -> None:
        self._items[budget.category] = budget

    def get(self, category: Category) -> Budget | None:
        return self._items.get(category)
