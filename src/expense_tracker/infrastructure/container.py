"""Composition root: the only place where dependencies are wired together."""

from dataclasses import dataclass

from expense_tracker.adapters.memory_repositories import (
    InMemoryBudgetRepository,
    InMemoryExpenseRepository,
)
from expense_tracker.adapters.presenters import (
    JsonPresenter,
    Presenter,
    TextPresenter,
)
from expense_tracker.adapters.sqlite_repositories import (
    SqliteBudgetRepository,
    SqliteExpenseRepository,
)
from expense_tracker.application.define_budget import DefineBudget
from expense_tracker.application.list_expenses import ListExpenses
from expense_tracker.application.monthly_summary import MonthlySummary
from expense_tracker.application.register_expense import RegisterExpense
from expense_tracker.application.repositories import (
    BudgetRepository,
    ExpenseRepository,
)
from expense_tracker.infrastructure.config import AUTHOR_NAME, Settings


@dataclass(frozen=True)
class App:
    define_budget: DefineBudget
    register_expense: RegisterExpense
    list_expenses: ListExpenses
    monthly_summary: MonthlySummary
    presenter: Presenter


def build_app(settings: Settings) -> App:
    expenses: ExpenseRepository
    budgets: BudgetRepository
    if settings.repository_type == "memory":
        expenses = InMemoryExpenseRepository()
        budgets = InMemoryBudgetRepository()
    else:
        expenses = SqliteExpenseRepository(settings.database_path)
        budgets = SqliteBudgetRepository(settings.database_path)

    presenter: Presenter
    if settings.output_format == "json":
        presenter = JsonPresenter(AUTHOR_NAME)
    else:
        presenter = TextPresenter(AUTHOR_NAME)

    return App(
        define_budget=DefineBudget(budgets),
        register_expense=RegisterExpense(expenses, budgets),
        list_expenses=ListExpenses(expenses),
        monthly_summary=MonthlySummary(expenses, budgets),
        presenter=presenter,
    )
