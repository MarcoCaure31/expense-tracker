import datetime as dt
from decimal import Decimal

import pytest

from expense_tracker.adapters.memory_repositories import (
    InMemoryBudgetRepository,
    InMemoryExpenseRepository,
)
from expense_tracker.application.define_budget import DefineBudget
from expense_tracker.application.dto import (
    DefineBudgetInput,
    ListExpensesInput,
    MonthlySummaryInput,
    RegisterExpenseInput,
)
from expense_tracker.application.list_expenses import ListExpenses
from expense_tracker.application.monthly_summary import MonthlySummary
from expense_tracker.application.register_expense import RegisterExpense
from expense_tracker.domain.errors import (
    AmountExceedsMaximumError,
    FutureDateError,
    InvalidBudgetError,
    InvalidCategoryError,
    InvalidPeriodError,
)

TODAY = dt.date.today()


@pytest.fixture
def repos():
    return InMemoryExpenseRepository(), InMemoryBudgetRepository()


def register(repos, amount, category="comida", date=TODAY):
    expenses, budgets = repos
    return RegisterExpense(expenses, budgets).execute(
        RegisterExpenseInput(amount, category, date, "test")
    )


def define(repos, category, amount):
    DefineBudget(repos[1]).execute(DefineBudgetInput(category, amount))


def test_define_budget_and_modify_it(repos):
    define(repos, "comida", "500")
    define(repos, "comida", "600")
    assert repos[1].get(next(iter(repos[1]._items))).monthly_amount == Decimal("600.00")


def test_define_budget_rejects_zero(repos):
    with pytest.raises(InvalidBudgetError):
        define(repos, "comida", "0")


def test_register_without_budget_has_no_alert(repos):
    result = register(repos, "100")
    assert result.alert is None
    assert result.budget is None


def test_register_below_threshold_has_no_alert(repos):
    define(repos, "comida", "1000")
    assert register(repos, "700").alert is None


def test_register_at_threshold_gives_near_limit(repos):
    define(repos, "comida", "1000")
    assert register(repos, "710").alert == "CERCA DEL LÍMITE"


def test_register_over_budget_gives_exceeded_but_saves(repos):
    define(repos, "comida", "100")
    result = register(repos, "150")
    assert result.alert == "EXCEDIDO"
    assert len(repos[0].list_by_month(TODAY.year, TODAY.month)) == 1


def test_total_accumulates_in_the_month_of_the_expense(repos):
    define(repos, "comida", "1000")
    register(repos, "300")
    result = register(repos, "400")
    assert result.category_total == Decimal("700.00")


def test_rejected_expense_is_not_saved(repos):
    with pytest.raises(AmountExceedsMaximumError):
        register(repos, "801")
    assert repos[0].list_by_month(TODAY.year, TODAY.month) == []


def test_register_rejects_unknown_category(repos):
    with pytest.raises(InvalidCategoryError):
        register(repos, "10", category="viajes")


def test_register_rejects_future_date(repos):
    with pytest.raises(FutureDateError):
        register(repos, "10", date=TODAY + dt.timedelta(days=1))


def test_list_filters_by_category(repos):
    register(repos, "10", "comida")
    register(repos, "20", "salud")
    use_case = ListExpenses(repos[0])
    everything = use_case.execute(ListExpensesInput(TODAY.year, TODAY.month))
    only_health = use_case.execute(ListExpensesInput(TODAY.year, TODAY.month, "salud"))
    assert len(everything) == 2
    assert [e.category for e in only_health] == ["salud"]


def test_list_rejects_invalid_month(repos):
    with pytest.raises(InvalidPeriodError):
        ListExpenses(repos[0]).execute(ListExpensesInput(TODAY.year, 13))


def test_monthly_summary_shows_status_per_category(repos):
    define(repos, "comida", "100")
    register(repos, "150", "comida")
    summary = MonthlySummary(*repos).execute(
        MonthlySummaryInput(TODAY.year, TODAY.month)
    )
    by_name = {c.category: c for c in summary.categories}
    assert len(summary.categories) == 5
    assert by_name["comida"].status == "EXCEDIDO"
    assert by_name["comida"].remaining == Decimal("-50.00")
    assert by_name["salud"].status == "SIN PRESUPUESTO"
