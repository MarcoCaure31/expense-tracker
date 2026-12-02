"""Use case: monthly summary by category."""

from decimal import Decimal

from expense_tracker.application.dto import (
    CategorySummary,
    MonthlySummaryInput,
    MonthlySummaryOutput,
)
from expense_tracker.application.repositories import (
    BudgetRepository,
    ExpenseRepository,
)
from expense_tracker.domain.budget_status import evaluate_budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.errors import InvalidPeriodError


class MonthlySummary:
    def __init__(self, expenses: ExpenseRepository, budgets: BudgetRepository) -> None:
        self._expenses = expenses
        self._budgets = budgets

    def execute(self, data: MonthlySummaryInput) -> MonthlySummaryOutput:
        if not 1 <= data.month <= 12:
            raise InvalidPeriodError("El mes debe estar entre 1 y 12.")
        lines = []
        for category in Category:
            spent = sum(
                (
                    e.amount
                    for e in self._expenses.list_by_month(
                        data.year, data.month, category
                    )
                ),
                Decimal("0"),
            )
            budget = self._budgets.get(category)
            budget_amount = budget.monthly_amount if budget else None
            remaining = budget_amount - spent if budget_amount is not None else None
            status = evaluate_budget(spent, budget_amount)
            lines.append(
                CategorySummary(
                    category=category.value,
                    spent=spent,
                    budget=budget_amount,
                    remaining=remaining,
                    status=status.value,
                )
            )
        return MonthlySummaryOutput(data.year, data.month, lines)
