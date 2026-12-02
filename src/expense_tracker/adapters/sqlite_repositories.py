"""SQLite repositories (persistent storage)."""

import datetime as dt
import sqlite3
from decimal import Decimal
from pathlib import Path

from expense_tracker.application.repositories import (
    BudgetRepository,
    ExpenseRepository,
)
from expense_tracker.domain.budget import Budget
from expense_tracker.domain.category import Category
from expense_tracker.domain.expense import Expense

_SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount TEXT NOT NULL,
    category TEXT NOT NULL,
    date TEXT NOT NULL,
    description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS budgets (
    category TEXT PRIMARY KEY,
    monthly_amount TEXT NOT NULL
);
"""


def _connect(path: str) -> sqlite3.Connection:
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.executescript(_SCHEMA)
    return connection


class SqliteExpenseRepository(ExpenseRepository):
    def __init__(self, path: str) -> None:
        self._path = path

    def add(self, expense: Expense) -> Expense:
        with _connect(self._path) as conn:
            cursor = conn.execute(
                "INSERT INTO expenses (amount, category, date, description) "
                "VALUES (?, ?, ?, ?)",
                (
                    str(expense.amount),
                    expense.category.value,
                    expense.date.isoformat(),
                    expense.description,
                ),
            )
            new_id = cursor.lastrowid
        conn.close()
        return Expense(
            expense.amount, expense.category, expense.date, expense.description, new_id
        )

    def list_by_month(
        self, year: int, month: int, category: Category | None = None
    ) -> list[Expense]:
        prefix = f"{year:04d}-{month:02d}-%"
        query = "SELECT id, amount, category, date, description FROM expenses "
        query += "WHERE date LIKE ?"
        params: list[str] = [prefix]
        if category is not None:
            query += " AND category = ?"
            params.append(category.value)
        query += " ORDER BY date, id"
        with _connect(self._path) as conn:
            rows = conn.execute(query, params).fetchall()
        conn.close()
        return [
            Expense(
                Decimal(amount),
                Category(cat),
                dt.date.fromisoformat(date),
                description,
                row_id,
            )
            for row_id, amount, cat, date, description in rows
        ]


class SqliteBudgetRepository(BudgetRepository):
    def __init__(self, path: str) -> None:
        self._path = path

    def save(self, budget: Budget) -> None:
        with _connect(self._path) as conn:
            conn.execute(
                "INSERT INTO budgets (category, monthly_amount) VALUES (?, ?) "
                "ON CONFLICT(category) DO UPDATE SET "
                "monthly_amount = excluded.monthly_amount",
                (budget.category.value, str(budget.monthly_amount)),
            )
        conn.close()

    def get(self, category: Category) -> Budget | None:
        with _connect(self._path) as conn:
            row = conn.execute(
                "SELECT monthly_amount FROM budgets WHERE category = ?",
                (category.value,),
            ).fetchone()
        conn.close()
        if row is None:
            return None
        return Budget(category, Decimal(row[0]))
