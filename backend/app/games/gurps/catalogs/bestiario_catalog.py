"""Catálogo do GURPS 4e Bestiário 1 (stats + página)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_PATH = Path(__file__).resolve().parent / "gurps_bestiario1.json"


@lru_cache(maxsize=1)
def carregar_catalogo_bestiario() -> dict[str, Any]:
    with _PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("catálogo de bestiário GURPS inválido")
    return data


def listar_bestiario() -> list[dict[str, Any]]:
    return [dict(item) for item in carregar_catalogo_bestiario().get("criaturas") or []]


def obter_bestiario_por_slug(slug: str) -> dict[str, Any] | None:
    alvo = str(slug or "").strip().lower()
    if not alvo:
        return None
    for item in listar_bestiario():
        if str(item.get("slug") or "").strip().lower() == alvo:
            return dict(item)
    return None


def filtrar_bestiario(
    q: str | None = None,
    classe: str | None = None,
    *,
    skip: int = 0,
    limit: int = 200,
) -> tuple[list[dict[str, Any]], int]:
    rows = listar_bestiario()
    termo = str(q or "").strip().casefold()
    classe_f = str(classe or "").strip().casefold()
    if termo:
        rows = [
            r
            for r in rows
            if termo in str(r.get("nome") or "").casefold()
            or termo in str(r.get("classe") or "").casefold()
            or termo in str(r.get("slug") or "").casefold()
        ]
    if classe_f:
        rows = [r for r in rows if str(r.get("classe") or "").casefold() == classe_f]
    total = len(rows)
    return rows[skip : skip + limit], total
