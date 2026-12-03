"""Command line interface (argparse)."""

import argparse
import datetime as dt
import sys

from expense_tracker.application.dto import (
    DefineBudgetInput,
    ListExpensesInput,
    MonthlySummaryInput,
    RegisterExpenseInput,
)
from expense_tracker.domain.errors import DomainError, InvalidPeriodError
from expense_tracker.infrastructure.config import ConfigError, load_settings
from expense_tracker.infrastructure.container import App, build_app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense-tracker", description="Control de gastos personales"
    )
    parser.add_argument(
        "--format", choices=["text", "json"], help="output format (overrides .env)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    budget = sub.add_parser("budget", help="define the monthly budget of a category")
    budget.add_argument("category")
    budget.add_argument("amount")

    add = sub.add_parser("add", help="register an expense")
    add.add_argument("amount")
    add.add_argument("category")
    add.add_argument("--date", help="YYYY-MM-DD (default: today)")
    add.add_argument("--description", default="")

    lst = sub.add_parser("list", help="list the expenses of a month")
    lst.add_argument("--month", help="YYYY-MM (default: current month)")
    lst.add_argument("--category")

    summary = sub.add_parser("summary", help="monthly summary by category")
    summary.add_argument("--month", help="YYYY-MM (default: current month)")
    return parser


def _parse_month(text: str | None) -> tuple[int, int]:
    if text is None:
        today = dt.date.today()
        return today.year, today.month
    try:
        year_text, month_text = text.split("-")
        return int(year_text), int(month_text)
    except ValueError:
        raise InvalidPeriodError(
            "El mes debe tener formato AAAA-MM (por ejemplo 2026-12)."
        ) from None


def _parse_date(text: str | None) -> dt.date:
    if text is None:
        return dt.date.today()
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise InvalidPeriodError(
            "La fecha debe tener formato AAAA-MM-DD (por ejemplo 2026-12-02)."
        ) from None


def _run(args: argparse.Namespace, app: App) -> str:
    if args.command == "budget":
        result = app.define_budget.execute(
            DefineBudgetInput(args.category, args.amount)
        )
        return app.presenter.budget(result)
    if args.command == "add":
        registered = app.register_expense.execute(
            RegisterExpenseInput(
                args.amount, args.category, _parse_date(args.date), args.description
            )
        )
        return app.presenter.registered(registered)
    year, month = _parse_month(args.month)
    if args.command == "list":
        expenses = app.list_expenses.execute(
            ListExpensesInput(year, month, args.category)
        )
        return app.presenter.expenses(expenses)
    summary = app.monthly_summary.execute(MonthlySummaryInput(year, month))
    return app.presenter.summary(summary)


def main(argv: list[str] | None = None) -> int:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        try:
            reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass

    args = build_parser().parse_args(argv)
    try:
        app = build_app(load_settings(args.format))
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    try:
        print(_run(args, app))
        return 0
    except DomainError as exc:
        print(app.presenter.error(str(exc)))
        return 1
