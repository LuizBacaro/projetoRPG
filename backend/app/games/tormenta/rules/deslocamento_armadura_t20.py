"""Deslocamento com armadura — Tormenta 20 / Heróis de Arton."""

from __future__ import annotations

import unicodedata
from typing import Any, Iterable


def _norm(texto: str | None) -> str:
    bruto = unicodedata.normalize("NFKD", str(texto or ""))
    sem_acento = "".join(c for c in bruto if not unicodedata.combining(c))
    return " ".join(sem_acento.casefold().split())


def _eh_armadura_pedra(item: dict[str, Any]) -> bool:
    nome = _norm(item.get("nome") or item.get("slug"))
    return "armadura de pedra" in nome or nome == "armadura_de_pedra"


def _eh_pesada(item: dict[str, Any]) -> bool:
    tipo = str(item.get("tipo") or "").strip().lower()
    cat = _norm(item.get("categoria") or item.get("nome"))
    return tipo == "pesada" or "armadura pesada" in cat


def deslocamento_com_armadura(
    deslocamento_base_m: int,
    itens_protecao: Iterable[dict[str, Any]] | None,
) -> int:
    """
    Armadura pesada reduz 3 m. Armadura de Pedra reduz o deslocamento à metade
    (Heróis de Arton), em vez dos 3 m.
    """
    base = max(0, int(deslocamento_base_m or 0))
    itens = [it for it in (itens_protecao or []) if isinstance(it, dict)]
    if any(_eh_armadura_pedra(it) for it in itens):
        return base // 2
    if any(_eh_pesada(it) for it in itens):
        return max(0, base - 3)
    return base
