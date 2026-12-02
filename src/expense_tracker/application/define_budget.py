"""Use case: define the monthly budget of a category."""

from expense_tracker.application.dto import BudgetOutput, DefineBudgetInput
from expense_tracker.application.repositories import BudgetRepository
from expense_tracker.domain.budget import Budget
from expense_tracker.domain.category import Category


class DefineBudget:
    def __init__(self, budgets: BudgetRepository) -> None:
        self._budgets = budgets

    def execute(self, data: DefineBudgetInput) -> BudgetOutput:
        category = Category.from_text(data.category)
        budget = Budget(category, data.monthly_amount)
        self._budgets.save(budget)
        return BudgetOutput(category.value, budget.monthly_amount)
