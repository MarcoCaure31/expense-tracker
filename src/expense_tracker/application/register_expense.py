"""Use case: register an expense and evaluate the budget alert."""

from decimal import Decimal

from expense_tracker.application.dto import (
    RegisterExpenseInput,
    RegisterExpenseOutput,
)
from expense_tracker.application.mappers import expense_to_output
from expense_tracker.application.repositories import (
    BudgetRepository,
    ExpenseRepository,
)
from expense_tracker.domain.budget_status import BudgetStatus, evaluate_budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.expense import Expense


class RegisterExpense:
    def __init__(self, expenses: ExpenseRepository, budgets: BudgetRepository) -> None:
        self._expenses = expenses
        self._budgets = budgets

    def execute(self, data: RegisterExpenseInput) -> RegisterExpenseOutput:
        category = Category.from_text(data.category)
        expense = Expense(data.amount, category, data.date, data.description)

        previous = self._expenses.list_by_month(
            expense.date.year, expense.date.month, category
        )
        total = sum((e.amount for e in previous), Decimal("0")) + expense.amount

        budget = self._budgets.get(category)
        budget_amount = budget.monthly_amount if budget else None
        status = evaluate_budget(total, budget_amount)

        saved = self._expenses.add(expense)

        alert = (
            status.value
            if status in (BudgetStatus.NEAR_LIMIT, BudgetStatus.EXCEEDED)
            else None
        )
        return RegisterExpenseOutput(
            expense=expense_to_output(saved),
            category_total=total,
            budget=budget_amount,
            alert=alert,
        )
