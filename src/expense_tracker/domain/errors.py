"""Business errors raised by the domain layer."""


class DomainError(Exception):
    """Base class for every business rule violation."""


class InvalidAmountError(DomainError):
    """The amount is not a valid number or is not greater than zero."""


class AmountExceedsMaximumError(DomainError):
    """The amount is above the maximum allowed per expense."""


class InvalidCategoryError(DomainError):
    """The category is not one of the system categories."""


class FutureDateError(DomainError):
    """The expense date is in the future."""


class InvalidBudgetError(DomainError):
    """The monthly budget is not greater than zero."""


class InvalidPeriodError(DomainError):
    """The year or month is not valid."""
