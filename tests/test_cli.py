import json

import pytest

from expense_tracker.infrastructure.cli import main


@pytest.fixture(autouse=True)
def isolated_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("REPOSITORY_TYPE", "sqlite")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "cli.db"))
    monkeypatch.setenv("OUTPUT_FORMAT", "text")


def test_data_persists_between_runs(capsys):
    assert main(["add", "50", "comida", "--description", "Almuerzo"]) == 0
    capsys.readouterr()
    assert main(["list"]) == 0
    assert "Almuerzo" in capsys.readouterr().out


def test_near_limit_alert_uses_threshold_of_71_percent(capsys):
    main(["budget", "comida", "1000"])
    capsys.readouterr()
    assert main(["add", "700", "comida"]) == 0
    assert "ALERTA" not in capsys.readouterr().out
    assert main(["add", "20", "comida"]) == 0
    assert "ALERTA: CERCA DEL LÍMITE" in capsys.readouterr().out


def test_invalid_amount_shows_clear_message(capsys):
    assert main(["add", "0", "comida"]) == 1
    assert "mayor que cero" in capsys.readouterr().out


def test_future_date_is_rejected(capsys):
    assert main(["add", "10", "comida", "--date", "2999-01-01"]) == 1
    assert "no puede ser futura" in capsys.readouterr().out


def test_json_format_option(capsys):
    assert main(["--format", "json", "summary"]) == 0
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["author"] == "Marco Bryan Rivera Claure"
    assert len(parsed["data"]["categories"]) == 5
