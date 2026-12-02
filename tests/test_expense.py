import datetime as dt
from decimal import Decimal

import pytest

from expense_tracker.domain.category import Category
from expense_tracker.domain.errors import (
    AmountExceedsMaximumError,
    FutureDateError,
    InvalidAmountError,
    InvalidCategoryError,
)
from expense_tracker.domain.expense import Expense

TODAY = dt.date.today()


def make_expense(amount="50", date=TODAY):
    return Expense(amount, Category.COMIDA, date, "Almuerzo")


def test_valid_expense_is_created():
    expense = make_expense("50")
    assert expense.amount == Decimal("50.00")
    assert expense.category is Category.COMIDA


@pytest.mark.parametrize("amount", ["0", "-10"])
def test_amount_must_be_greater_than_zero(amount):
    with pytest.raises(InvalidAmountError):
        make_expense(amount)


def test_amount_must_be_a_number():
    with pytest.raises(InvalidAmountError):
        make_expense("abc")


def test_amount_cannot_exceed_maximum():
    with pytest.raises(AmountExceedsMaximumError):
        make_expense("800.01")


def test_amount_equal_to_maximum_is_accepted():
    assert make_expense("800").amount == Decimal("800.00")


def test_category_ignores_case_and_accents():
    assert Category.from_text("  EDUCACIÓN ") is Category.EDUCACION


def test_unknown_category_is_rejected():
    with pytest.raises(InvalidCategoryError):
        Category.from_text("viajes")


def test_future_date_is_rejected():
    with pytest.raises(FutureDateError):
        make_expense(date=TODAY + dt.timedelta(days=1))


def test_today_is_accepted():
    assert make_expense(date=TODAY).date == TODAY
