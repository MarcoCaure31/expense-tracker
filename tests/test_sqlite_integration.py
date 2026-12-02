import datetime as dt
from decimal import Decimal

from expense_tracker.adapters.sqlite_repositories import (
    SqliteBudgetRepository,
    SqliteExpenseRepository,
)
from expense_tracker.domain.budget import Budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.expense import Expense

TODAY = dt.date.today()


def test_expenses_survive_reopening_the_database(tmp_path):
    db = str(tmp_path / "test.db")
    first = SqliteExpenseRepository(db)
    saved = first.add(Expense("55.50", Category.SALUD, TODAY, "Farmacia"))
    assert saved.id == 1

    reopened = SqliteExpenseRepository(db)
    found = reopened.list_by_month(TODAY.year, TODAY.month, Category.SALUD)
    assert len(found) == 1
    assert found[0].amount == Decimal("55.50")
    assert found[0].description == "Farmacia"


def test_budget_is_persisted_and_replaced(tmp_path):
    db = str(tmp_path / "test.db")
    SqliteBudgetRepository(db).save(Budget(Category.COMIDA, "500"))
    SqliteBudgetRepository(db).save(Budget(Category.COMIDA, "800"))
    budget = SqliteBudgetRepository(db).get(Category.COMIDA)
    assert budget.monthly_amount == Decimal("800.00")
    assert SqliteBudgetRepository(db).get(Category.SALUD) is None
