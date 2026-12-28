"""Catálogo mecânico do grimório GURPS 4E (lista do capítulo Magia)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_PATH = Path(__file__).resolve().parent / "gurps_grimorio.json"


@lru_cache(maxsize=1)
def carregar_catalogo_magias() -> dict[str, Any]:
    with _PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("catálogo de magias GURPS inválido")
    return data


def listar_magias() -> list[dict[str, Any]]:
    return [dict(item) for item in carregar_catalogo_magias().get("itens") or []]


def obter_magia_por_nome(nome: str) -> dict[str, Any] | None:
    from app.games.gurps.rules.magia import normalizar_nome_magia

    alvo = normalizar_nome_magia(nome)
    if not alvo:
        return None
    for item in listar_magias():
        if normalizar_nome_magia(item.get("nome")) == alvo:
            return dict(item)
        if str(item.get("slug") or "") == alvo:
            return dict(item)
    return None
