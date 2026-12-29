"""Catálogo mecânico do módulo Supers (GURPS 3E)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_PATH = Path(__file__).resolve().parent / "gurps_supers.json"


@lru_cache(maxsize=1)
def carregar_catalogo_supers() -> dict[str, Any]:
    with _PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("catálogo Supers inválido")
    return data
