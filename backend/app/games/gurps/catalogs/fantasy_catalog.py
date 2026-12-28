"""Catálogo de raças da ambientação GURPS Fantasy (Yrth)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_PATH = Path(__file__).resolve().parent / "gurps_fantasy_racas.json"


@lru_cache(maxsize=1)
def carregar_catalogo_fantasy() -> dict[str, Any]:
    with _PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("catálogo Fantasy inválido")
    return data


def _item_por_slug(chave: str, slug: str) -> dict[str, Any] | None:
    alvo = str(slug or "").strip().lower()
    if not alvo:
        return None
    for item in carregar_catalogo_fantasy().get(chave) or []:
        if str(item.get("slug") or "").strip().lower() == alvo:
            return dict(item)
    return None


def raca_fantasy_por_slug(slug: str) -> dict[str, Any] | None:
    return _item_por_slug("racas", slug)


def criatura_fantasy_por_slug(slug: str) -> dict[str, Any] | None:
    return _item_por_slug("criaturas", slug)


def template_fantasy_por_slug(slug: str) -> dict[str, Any] | None:
    return _item_por_slug("templates", slug)
