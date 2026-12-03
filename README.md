# Expense Tracker

![CI](https://github.com/MarcoCaure31/expense-tracker/actions/workflows/ci.yml/badge.svg)

Personal expense tracker with monthly budgets per category, built with **Clean Architecture** in Python. It registers expenses, warns when a category approaches or exceeds its budget, and prints reports as readable text or JSON.

## Author

- **Name:** Marco Bryan Rivera Claure
- **ID card:** 10558371
- **Course project:** Practice 1 - Clean Architecture

## Personalized business rules

Derived from the ID card (D1 = 1, D2 = 7). Defined once in `src/expense_tracker/domain/business_rules.py`.

| Value | Formula | Result |
| --- | --- | --- |
| Alert threshold | 70 + D1 | 71 % of the budget |
| Maximum amount per expense | (D2 + 1) x 100 | 800 Bs |

Categories: `comida`, `transporte`, `entretenimiento`, `salud`, `educacion`.

## Business rules

1. An expense amount must be greater than zero and not exceed 800 Bs.
2. The category must be one of the five system categories.
3. The expense date cannot be in the future.
4. When registering an expense, the monthly total of its category (including the new expense) is compared to the budget: above 100 % shows `EXCEDIDO`, from 71 % shows `CERCA DEL LÍMITE`. The expense is always saved. Categories without a budget produce no alert.

## Requirements

Versions used during development:

| Tool | Version |
| --- | --- |
| Python | 3.15.2 |
| pip | 26.3 |
| Git | 2.42.0 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| Ruff | 0.17.6 |
| import-linter | 2.17 |
| python-dotenv | 1.2.4 |

The project requires Python 3.12 or newer. SQLite is included with Python.

## Installation (Windows PowerShell)

```powershell
git clone https://github.com/MarcoCaure31/expense-tracker.git
cd expense-tracker
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
```

On Linux or macOS, activate the environment with `source .venv/bin/activate` and copy the file with `cp .env.example .env`.

## Configuration

The system reads a `.env` file in the project root (copy `.env.example`):

| Variable | Values | Default | Description |
| --- | --- | --- | --- |
| `REPOSITORY_TYPE` | `sqlite`, `memory` | `sqlite` | Storage implementation. `memory` loses data when the program ends. |
| `DATABASE_PATH` | file path | `data/expenses.db` | SQLite database file (created automatically). |
| `OUTPUT_FORMAT` | `text`, `json` | `text` | Output format. The `--format` option overrides it. |

## Usage

```powershell
python -m expense_tracker.infrastructure budget comida 1000
python -m expense_tracker.infrastructure add 700 comida --description "Groceries"
python -m expense_tracker.infrastructure add 20 comida --date 2026-12-01 --description "Snack"
python -m expense_tracker.infrastructure list
python -m expense_tracker.infrastructure list --month 2026-12 --category comida
python -m expense_tracker.infrastructure summary
python -m expense_tracker.infrastructure --format json summary
```

| Command | Use case |
| --- | --- |
| `budget <category> <amount>` | Define or change a monthly budget |
| `add <amount> <category> [--date] [--description]` | Register an expense |
| `list [--month AAAA-MM] [--category]` | List the expenses of a month |
| `summary [--month AAAA-MM]` | Monthly summary by category |

## Quality commands

```powershell
pytest -v                          # run all tests
pytest --cov=expense_tracker       # tests with coverage
ruff format .                      # format the code
ruff check .                       # lint
lint-imports                       # verify the dependency rule
```

## Project structure

```
expense-tracker/
├── src/expense_tracker/
│   ├── domain/            # Entities, value rules, business errors
│   ├── application/       # Use cases, DTOs, repository interfaces
│   ├── adapters/          # In-memory and SQLite repositories, presenters
│   └── infrastructure/    # CLI, configuration, composition root
├── tests/                 # Unit, integration and CLI tests
├── docs/                  # Architecture diagram
├── .github/workflows/     # CI pipeline
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Architecture

```mermaid
flowchart TD
    I["infrastructure<br/>CLI, config, composition root"] --> A["adapters<br/>repositories, presenters"]
    A --> U["application<br/>use cases, DTOs, repository interfaces"]
    U --> D["domain<br/>entities and business rules"]
    I --> U
    I --> D
    A --> D
```

The dependency rule (outer layers depend on inner layers, never the reverse) is enforced automatically with **import-linter** (`lint-imports`) and in the CI pipeline. All wiring happens in a single place: `infrastructure/container.py`.

## Continuous integration

GitHub Actions runs on every push: format check, lint, dependency rule verification and tests.

## Sources

- Robert C. Martin, *Clean Architecture: A Craftsman's Guide to Software Structure and Design*.
- Python documentation: https://docs.python.org/3/
- SQLite documentation: https://www.sqlite.org/docs.html
- pytest documentation: https://docs.pytest.org/
- Ruff documentation: https://docs.astral.sh/ruff/
- import-linter documentation: https://import-linter.readthedocs.io/
- GitHub Actions documentation: https://docs.github.com/actions