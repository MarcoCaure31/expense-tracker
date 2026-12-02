"""Helpers to handle monetary amounts safely."""

from decimal import Decimal, InvalidOperation

from expense_tracker.domain.errors import InvalidAmountError

_TWO_PLACES = Decimal("0.01")


def to_money(value: object) -> Decimal:
    """Convert a value to a Decimal with two decimals."""
    if isinstance(value, bool):
        raise InvalidAmountError("El monto debe ser un número válido.")
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise InvalidAmountError("El monto debe ser un número válido.") from None
    if not amount.is_finite():
        raise InvalidAmountError("El monto debe ser un número válido.")
    return amount.quantize(_TWO_PLACES)
