"""The agents' run limits and scraper niches (agents/config.yaml)."""

from __future__ import annotations

from functools import cache
from typing import Any

import yaml

from agents.env import REPO

CONFIG = REPO / "agents" / "config.yaml"


@cache
def load() -> dict[str, Any]:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
