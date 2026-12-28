"""Importação de criatura do bestiário GURPS → ficha monstro."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.games.gurps.catalogs.bestiario_catalog import obter_bestiario_por_slug
from app.games.gurps.schemas.personagem import GurpsPericiaLinha, GurpsPersonagemCreate
from app.shared.exceptions.custom_exceptions import DadosInvalidos


def _int(row: dict[str, Any], key: str, default: int = 0) -> int:
    try:
        return int(row.get(key, default))
    except (TypeError, ValueError):
        return default


def mapear_bestiario_para_create(
    slug: str,
    *,
    nome_override: str | None = None,
) -> GurpsPersonagemCreate:
    entrada = obter_bestiario_por_slug(slug)
    if not entrada:
        raise DadosInvalidos("Criatura não encontrada no bestiário")
    if not entrada.get("importavel"):
        raise DadosInvalidos(
            "Este item é um modelo do livro e precisa de uma ficha base"
        )
    nome = (nome_override or entrada.get("nome") or "").strip()
    if not nome:
        raise DadosInvalidos("Entrada do bestiário sem nome")

    ataques = entrada.get("ataques") if isinstance(entrada.get("ataques"), list) else []
    primeiro = ataques[0] if ataques and isinstance(ataques[0], dict) else {}
    dano = str(primeiro.get("dano") or "").strip() or None
    nh = primeiro.get("nh")
    pericias = []
    for item in entrada.get("pericias") or []:
        if not isinstance(item, dict):
            continue
        pn = str(item.get("nome") or "").strip()
        if not pn:
            continue
        tipo = str(item.get("tipo") or "DX/M").strip() or "DX/M"
        if tipo in ("—", "-", ""):
            tipo = "DX/M"
        pericias.append(
            GurpsPericiaLinha(
                nome=pn[:500],
                tipo=tipo[:20],
                nh=_int(item, "nh"),
                custo=0,
            )
        )

    vb = entrada.get("vb")
    try:
        velocidade = Decimal(str(vb if vb is not None else 5))
    except Exception:
        velocidade = Decimal("5.00")

    return GurpsPersonagemCreate(
        tipo="monstro",
        nome=nome[:120],
        conceito=str(entrada.get("classe") or "Monstro")[:200],
        st_valor=max(1, _int(entrada, "st", 10)),
        dx_valor=max(1, _int(entrada, "dx", 10)),
        iq_valor=max(1, _int(entrada, "iq", 10)),
        ht_valor=max(1, _int(entrada, "ht", 10)),
        vontade_valor=_int(entrada, "vont", _int(entrada, "iq", 10)),
        percepcao_valor=_int(entrada, "per", _int(entrada, "iq", 10)),
        pvs_valor=max(1, _int(entrada, "pv", _int(entrada, "st", 10))),
        fadiga_valor=max(0, _int(entrada, "pf", _int(entrada, "ht", 10))),
        velocidade_valor=velocidade,
        deslocamento_valor=max(0, _int(entrada, "deslocamento", 5)),
        esquiva=_int(entrada, "esquiva"),
        aparar=_int(entrada, "aparar") if entrada.get("aparar") is not None else 0,
        dano_impacto=dano,
        dano_balanco=dano,
        pontos_total=(
            _int(entrada, "pontos") if entrada.get("pontos") is not None else 0
        ),
        pericias=pericias,
        extras={
            "bestiario_slug": entrada.get("slug"),
            "bestiario_fonte": "gurps_bestiario1",
            "pagina": entrada.get("pagina"),
            "rd": _int(entrada, "rd"),
            "rd_natural": _int(entrada, "rd"),
            "ataques": ataques,
            "arma": {
                "golp": dano or "",
                "bal": dano or "",
                "nh": str(nh or ""),
            },
        },
    )
