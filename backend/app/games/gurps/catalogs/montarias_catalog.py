"""Catálogo mecânico de montarias, carga e familiares típicos (GURPS 4e)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_PATH = Path(__file__).resolve().parent / "gurps_montarias_familiares.json"


@lru_cache(maxsize=1)
def carregar_catalogo_montarias() -> dict[str, Any]:
    with _PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("catálogo de montarias e familiares inválido")
    return data
