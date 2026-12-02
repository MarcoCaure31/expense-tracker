"""Repository interfaces. Implementations live in the adapters layer."""

from abc import ABC, abstractmethod

from expense_tracker.domain.budget import Budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.expense import Expense


class ExpenseRepository(ABC):
    @abstractmethod
    def add(self, expense: Expense) -> Expense:
        """Store an expense and return it with its assigned id."""

    @abstractmethod
    def list_by_month(
        self, year: int, month: int, category: Category | None = None
    ) -> list[Expense]:
        """Return the expenses of a month, optionally filtered by category."""


class BudgetRepository(ABC):
    @abstractmethod
    def save(self, budget: Budget) -> None:
        """Create or replace the budget of a category."""

    @abstractmethod
    def get(self, category: Category) -> Budget | None:
        """Return the budget of a category, or None if it has none."""
