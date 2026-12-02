"""Presenters: format use case outputs as readable text or JSON."""

import json
from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import date
from decimal import Decimal

from expense_tracker.application.dto import (
    BudgetOutput,
    ExpenseOutput,
    MonthlySummaryOutput,
    RegisterExpenseOutput,
)


class Presenter(ABC):
    @abstractmethod
    def budget(self, data: BudgetOutput) -> str: ...

    @abstractmethod
    def registered(self, data: RegisterExpenseOutput) -> str: ...

    @abstractmethod
    def expenses(self, data: list[ExpenseOutput]) -> str: ...

    @abstractmethod
    def summary(self, data: MonthlySummaryOutput) -> str: ...

    @abstractmethod
    def error(self, message: str) -> str: ...


def _bs(value: Decimal | None) -> str:
    return "-" if value is None else f"{value:.2f} Bs"


class TextPresenter(Presenter):
    def __init__(self, author: str) -> None:
        self._author = author

    def _header(self) -> str:
        return f"=== Control de gastos personales - {self._author} ==="

    def budget(self, data: BudgetOutput) -> str:
        return (
            f"{self._header()}\n"
            f"Presupuesto de '{data.category}' definido en "
            f"{_bs(data.monthly_amount)} por mes."
        )

    def registered(self, data: RegisterExpenseOutput) -> str:
        e = data.expense
        lines = [
            self._header(),
            f"Gasto #{e.id} registrado: {_bs(e.amount)} en '{e.category}' "
            f"el {e.date.isoformat()} ({e.description}).",
            f"Total del mes en '{e.category}': {_bs(data.category_total)} "
            f"de {_bs(data.budget)}.",
        ]
        if data.alert:
            lines.append(f"ALERTA: {data.alert}")
        return "\n".join(lines)

    def expenses(self, data: list[ExpenseOutput]) -> str:
        lines = [self._header()]
        if not data:
            lines.append("No hay gastos para ese período.")
            return "\n".join(lines)
        for e in data:
            lines.append(
                f"#{e.id:<3} {e.date.isoformat()}  {e.category:<16} "
                f"{_bs(e.amount):>12}  {e.description}"
            )
        total = sum((e.amount for e in data), Decimal("0"))
        lines.append(f"Total: {_bs(total)} ({len(data)} gastos)")
        return "\n".join(lines)

    def summary(self, data: MonthlySummaryOutput) -> str:
        lines = [
            self._header(),
            f"Resumen de {data.month:02d}/{data.year}",
            f"{'Categoría':<16} {'Gastado':>12} {'Presupuesto':>12} "
            f"{'Restante':>12}  Estado",
        ]
        for c in data.categories:
            lines.append(
                f"{c.category:<16} {_bs(c.spent):>12} {_bs(c.budget):>12} "
                f"{_bs(c.remaining):>12}  {c.status}"
            )
        return "\n".join(lines)

    def error(self, message: str) -> str:
        return f"{self._header()}\nERROR: {message}"


def _encode(value: object) -> str:
    if isinstance(value, Decimal):
        return f"{value:.2f}"
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError(f"Cannot serialize {type(value).__name__}")


class JsonPresenter(Presenter):
    def __init__(self, author: str) -> None:
        self._author = author

    def _dump(self, kind: str, data: object) -> str:
        payload = {"author": self._author, "type": kind, "data": data}
        return json.dumps(payload, default=_encode, ensure_ascii=False, indent=2)

    def budget(self, data: BudgetOutput) -> str:
        return self._dump("budget", asdict(data))

    def registered(self, data: RegisterExpenseOutput) -> str:
        return self._dump("registered_expense", asdict(data))

    def expenses(self, data: list[ExpenseOutput]) -> str:
        return self._dump("expenses", [asdict(e) for e in data])

    def summary(self, data: MonthlySummaryOutput) -> str:
        return self._dump("monthly_summary", asdict(data))

    def error(self, message: str) -> str:
        return self._dump("error", {"message": message})
