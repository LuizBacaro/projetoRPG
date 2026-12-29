"""Catálogo mecânico de veículos comuns (GURPS 4e, capítulo de tecnologia)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_PATH = Path(__file__).resolve().parent / "gurps_veiculos.json"


@lru_cache(maxsize=1)
def carregar_catalogo_veiculos() -> dict[str, Any]:
    with _PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("catálogo de veículos inválido")
    return data
