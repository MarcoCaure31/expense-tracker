from decimal import Decimal

import pytest
from expense_tracker.domain.budget_status import BudgetStatus, evaluate_budget

from expense_tracker.domain.budget import Budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.errors import InvalidBudgetError


def test_without_budget_status_is_no_budget():
    assert evaluate_budget(Decimal("500"), None) is BudgetStatus.NO_BUDGET


def test_below_threshold_is_ok():
    assert evaluate_budget(Decimal("70.99"), Decimal("100")) is BudgetStatus.OK


def test_reaching_threshold_is_near_limit():
    assert evaluate_budget(Decimal("71"), Decimal("100")) is BudgetStatus.NEAR_LIMIT


def test_exactly_100_percent_is_still_near_limit():
    assert evaluate_budget(Decimal("100"), Decimal("100")) is BudgetStatus.NEAR_LIMIT


def test_above_100_percent_is_exceeded():
    assert evaluate_budget(Decimal("100.01"), Decimal("100")) is BudgetStatus.EXCEEDED


@pytest.mark.parametrize("amount", ["0", "-5"])
def test_budget_must_be_greater_than_zero(amount):
    with pytest.raises(InvalidBudgetError):
        Budget(Category.SALUD, Decimal(amount))
