"""Importação Fantasy (Yrth) → ficha NPC/monstro."""

from __future__ import annotations

from decimal import ROUND_FLOOR, Decimal
from typing import Any

from app.games.gurps.catalogs.fantasy_catalog import (
    criatura_fantasy_por_slug,
    template_fantasy_por_slug,
)
from app.games.gurps.schemas.personagem import GurpsPersonagemCreate
from app.shared.exceptions.custom_exceptions import DadosInvalidos


def _int(row: dict[str, Any], key: str, default: int = 0) -> int:
    try:
        return int(row.get(key, default))
    except (TypeError, ValueError):
        return default


def _vb(ht: int, dx: int) -> Decimal:
    return (Decimal(ht) + Decimal(dx)) / Decimal("4")


def mapear_fantasy_criatura_para_create(
    slug: str,
    *,
    nome_override: str | None = None,
) -> GurpsPersonagemCreate:
    entrada = criatura_fantasy_por_slug(slug)
    if not entrada:
        raise DadosInvalidos("Criatura não encontrada no catálogo Fantasy")
    nome = (nome_override or entrada.get("nome") or "").strip()
    if not nome:
        raise DadosInvalidos("Criatura Fantasy sem nome")

    st = max(1, _int(entrada, "st", 10))
    dx = max(1, _int(entrada, "dx", 10))
    iq = max(1, _int(entrada, "iq", 10))
    ht = max(1, _int(entrada, "ht", 10))
    vb = _vb(ht, dx)
    desloc = max(
        0,
        _int(entrada, "deslocamento", int(vb.to_integral_value(rounding=ROUND_FLOOR))),
    )
    dano = str(entrada.get("dano") or "").strip() or None
    rd = max(0, _int(entrada, "rd"))

    return GurpsPersonagemCreate(
        tipo="npc",
        nome=nome[:120],
        conceito=str(entrada.get("nome") or "Criatura de Yrth")[:200],
        st_valor=st,
        dx_valor=dx,
        iq_valor=iq,
        ht_valor=ht,
        vontade_valor=iq,
        percepcao_valor=iq,
        pvs_valor=st,
        fadiga_valor=ht,
        velocidade_valor=vb,
        deslocamento_valor=desloc,
        esquiva=int(vb.to_integral_value(rounding=ROUND_FLOOR)) + 3,
        dano_impacto=dano,
        dano_balanco=dano,
        extras={
            "ambientacao": "fantasy",
            "fantasy_criatura_slug": entrada.get("slug"),
            "bestiario_fonte": "gurps_fantasy",
            "pagina": entrada.get("pagina"),
            "rd": rd,
            "rd_natural": rd,
            "arma": {
                "golp": dano or "",
                "bal": dano or "",
                "nh": str(dx),
            },
        },
    )


def mapear_fantasy_template_para_create(
    slug: str,
    *,
    nome_override: str | None = None,
) -> GurpsPersonagemCreate:
    entrada = template_fantasy_por_slug(slug)
    if not entrada:
        raise DadosInvalidos("Template não encontrado no catálogo Fantasy")
    nome_template = str(entrada.get("nome") or "").strip()
    nome = (nome_override or nome_template).strip()
    if not nome:
        raise DadosInvalidos("Template Fantasy sem nome")
    pontos = max(0, _int(entrada, "pontos"))
    return GurpsPersonagemCreate(
        tipo="npc",
        nome=nome[:120],
        conceito=nome_template[:200],
        pontos_total=pontos,
        extras={
            "ambientacao": "fantasy",
            "template_fantasy": entrada.get("slug"),
            "pagina": entrada.get("pagina"),
        },
    )
