"""Expense categories of the system."""

import unicodedata
from enum import Enum

from expense_tracker.domain.errors import InvalidCategoryError


class Category(Enum):
    COMIDA = "comida"
    TRANSPORTE = "transporte"
    ENTRETENIMIENTO = "entretenimiento"
    SALUD = "salud"
    EDUCACION = "educacion"

    @classmethod
    def from_text(cls, text: str) -> "Category":
        """Build a category from free text (ignores case and accents)."""
        normalized = _normalize(str(text))
        for category in cls:
            if category.value == normalized:
                return category
        valid = ", ".join(c.value for c in cls)
        raise InvalidCategoryError(
            f"La categoría '{text}' no existe. Categorías válidas: {valid}."
        )


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
