"""Read settings from the environment, falling back to the repo's .env file.

Values are never printed or logged. .env is git-ignored; in the cloud the same
names come from GitHub Secrets.
"""

from __future__ import annotations

import os
from functools import cache
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


@cache
def _dotenv() -> dict[str, str]:
    path = REPO / ".env"
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip().removeprefix("export ").strip()] = value.strip().strip('"').strip("'")
    return values


def get(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name) or _dotenv().get(name) or default


def need(name: str) -> str:
    value = get(name)
    if not value:
        raise KeyError(f"{name} is not set (add it to .env)")
    return value
