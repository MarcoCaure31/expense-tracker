"""Use case: list the expenses of a month."""

from expense_tracker.application.dto import ExpenseOutput, ListExpensesInput
from expense_tracker.application.mappers import expense_to_output
from expense_tracker.application.repositories import ExpenseRepository
from expense_tracker.domain.category import Category
from expense_tracker.domain.errors import InvalidPeriodError


class ListExpenses:
    def __init__(self, expenses: ExpenseRepository) -> None:
        self._expenses = expenses

    def execute(self, data: ListExpensesInput) -> list[ExpenseOutput]:
        if not 1 <= data.month <= 12:
            raise InvalidPeriodError("El mes debe estar entre 1 y 12.")
        category = Category.from_text(data.category) if data.category else None
        expenses = self._expenses.list_by_month(data.year, data.month, category)
        return [expense_to_output(e) for e in expenses]
