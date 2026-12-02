import datetime as dt
import json
from decimal import Decimal

from expense_tracker.adapters.presenters import JsonPresenter, TextPresenter
from expense_tracker.application.dto import (
    CategorySummary,
    ExpenseOutput,
    MonthlySummaryOutput,
    RegisterExpenseOutput,
)

AUTHOR = "Marco Bryan Rivera Claure"


def make_registered(alert):
    expense = ExpenseOutput(
        1, Decimal("710.00"), "comida", dt.date(2026, 12, 1), "Almuerzo"
    )
    return RegisterExpenseOutput(expense, Decimal("710.00"), Decimal("1000.00"), alert)


def test_text_shows_author_and_alert():
    text = TextPresenter(AUTHOR).registered(make_registered("CERCA DEL LÍMITE"))
    assert AUTHOR in text
    assert "ALERTA: CERCA DEL LÍMITE" in text


def test_text_without_alert_has_no_alert_line():
    text = TextPresenter(AUTHOR).registered(make_registered(None))
    assert "ALERTA" not in text


def test_text_error_message():
    text = TextPresenter(AUTHOR).error("El monto debe ser mayor que cero.")
    assert "ERROR: El monto debe ser mayor que cero." in text


def test_json_is_valid_and_contains_author():
    raw = JsonPresenter(AUTHOR).registered(make_registered("EXCEDIDO"))
    parsed = json.loads(raw)
    assert parsed["author"] == AUTHOR
    assert parsed["data"]["alert"] == "EXCEDIDO"
    assert parsed["data"]["expense"]["date"] == "2026-12-01"
    assert parsed["data"]["category_total"] == "710.00"


def test_json_keeps_accents():
    raw = JsonPresenter(AUTHOR).registered(make_registered("CERCA DEL LÍMITE"))
    assert "LÍMITE" in raw


def test_summary_lists_each_category_in_both_formats():
    summary = MonthlySummaryOutput(
        2026,
        12,
        [CategorySummary("salud", Decimal("0"), None, None, "SIN PRESUPUESTO")],
    )
    assert "SIN PRESUPUESTO" in TextPresenter(AUTHOR).summary(summary)
    parsed = json.loads(JsonPresenter(AUTHOR).summary(summary))
    assert parsed["data"]["categories"][0]["budget"] is None
