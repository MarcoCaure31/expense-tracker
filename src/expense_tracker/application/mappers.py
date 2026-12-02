"""Conversion from domain entities to output DTOs."""

from expense_tracker.application.dto import ExpenseOutput
from expense_tracker.domain.expense import Expense


def expense_to_output(expense: Expense) -> ExpenseOutput:
    return ExpenseOutput(
        id=expense.id,
        amount=expense.amount,
        category=expense.category.value,
        date=expense.date,
        description=expense.description,
    )
