"""Configuration loading (environment variables and .env file)."""

import os
from dataclasses import dataclass

from dotenv import find_dotenv, load_dotenv

AUTHOR_NAME = "Marco Bryan Rivera Claure"

_REPOSITORY_TYPES = ("sqlite", "memory")
_OUTPUT_FORMATS = ("text", "json")


class ConfigError(Exception):
    """The configuration is invalid."""


@dataclass(frozen=True)
class Settings:
    repository_type: str
    database_path: str
    output_format: str


def load_settings(output_format: str | None = None) -> Settings:
    """Read settings from the environment. A CLI option overrides OUTPUT_FORMAT."""
    load_dotenv(find_dotenv(usecwd=True))
    repository_type = os.getenv("REPOSITORY_TYPE", "sqlite").strip().lower()
    database_path = os.getenv("DATABASE_PATH", "data/expenses.db").strip()
    fmt = (output_format or os.getenv("OUTPUT_FORMAT", "text")).strip().lower()

    if repository_type not in _REPOSITORY_TYPES:
        raise ConfigError(
            f"REPOSITORY_TYPE must be one of {_REPOSITORY_TYPES}, "
            f"got '{repository_type}'."
        )
    if fmt not in _OUTPUT_FORMATS:
        raise ConfigError(
            f"OUTPUT_FORMAT must be one of {_OUTPUT_FORMATS}, got '{fmt}'."
        )
    return Settings(repository_type, database_path, fmt)
