"""Importação de criatura do bestiário GURPS → ficha monstro."""

from __future__ import annotations

from decimal import Decimal
from math import floor
from typing import Any

from app.games.gurps.catalogs.bestiario_catalog import obter_bestiario_por_slug
from app.games.gurps.schemas.personagem import (
    GurpsDesvantagemLinha,
    GurpsPericiaLinha,
    GurpsPersonagemCreate,
    GurpsVantagemLinha,
)
from app.shared.exceptions.custom_exceptions import DadosInvalidos

HUMANO_PADRAO: dict[str, Any] = {
    "slug": "humano_padrao",
    "nome": "Humano padrão",
    "classe": "Humano",
    "importavel": True,
    "st": 10,
    "dx": 10,
    "iq": 10,
    "ht": 10,
    "pv": 10,
    "vont": 10,
    "per": 10,
    "pf": 10,
    "vb": 5.0,
    "deslocamento": 5,
    "esquiva": 8,
    "aparar": 0,
    "rd": 0,
    "pontos": 0,
    "ataques": [],
    "pericias": [],
}


def _int(row: dict[str, Any], key: str, default: int = 0) -> int:
    try:
        return int(row.get(key, default))
    except (TypeError, ValueError):
        return default


def _float(row: dict[str, Any], key: str, default: float = 0.0) -> float:
    try:
        return float(row.get(key, default))
    except (TypeError, ValueError):
        return default


def _base_do_modelo(modelo: dict[str, Any], base_slug: str | None) -> dict[str, Any]:
    slug = (
        str(base_slug or modelo.get("base_padrao") or "humano_padrao").strip().lower()
    )
    if slug in ("", "humano_padrao", "humano"):
        return dict(HUMANO_PADRAO)
    base = obter_bestiario_por_slug(slug)
    if not base or not base.get("importavel") or base.get("modelo"):
        raise DadosInvalidos("Escolha uma ficha base importável para este modelo")
    return dict(base)


def _aplicar_modelo(modelo: dict[str, Any], base: dict[str, Any]) -> dict[str, Any]:
    mods = modelo.get("mods") if isinstance(modelo.get("mods"), dict) else {}
    st_base = _int(base, "st", 10)
    dx_base = _int(base, "dx", 10)
    iq_base = _int(base, "iq", 10)
    ht_base = _int(base, "ht", 10)
    st = max(1, st_base + _int(mods, "st"))
    dx = max(1, dx_base + _int(mods, "dx"))
    iq = max(1, iq_base + _int(mods, "iq"))
    ht = max(1, ht_base + _int(mods, "ht"))
    pv = max(1, _int(base, "pv", st_base) + (st - st_base) + _int(mods, "pv"))
    pf = max(0, _int(base, "pf", ht_base) + (ht - ht_base) + _int(mods, "pf"))
    vont = max(1, _int(base, "vont", iq_base) + (iq - iq_base) + _int(mods, "vont"))
    per = max(1, _int(base, "per", iq_base) + (iq - iq_base) + _int(mods, "per"))
    vb = max(0.25, _float(base, "vb", 5.0) + _float(mods, "vb"))
    desloc = max(0, _int(base, "deslocamento", floor(vb)) + _int(mods, "deslocamento"))
    rd = max(0, _int(base, "rd") + _int(modelo, "rd"))
    saida = dict(base)
    saida.update(
        {
            "st": st,
            "dx": dx,
            "iq": iq,
            "ht": ht,
            "pv": pv,
            "pf": pf,
            "vont": vont,
            "per": per,
            "vb": vb,
            "deslocamento": desloc,
            "esquiva": floor(vb) + 3,
            "rd": rd,
            "pontos": modelo.get("pontos", base.get("pontos")),
            "vantagens": list(modelo.get("vantagens") or []),
            "desvantagens": list(modelo.get("desvantagens") or []),
        }
    )
    return saida


def _pericias(entrada: dict[str, Any]) -> list[GurpsPericiaLinha]:
    pericias: list[GurpsPericiaLinha] = []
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
    return pericias


def _vantagens(itens: Any) -> list[GurpsVantagemLinha]:
    saida: list[GurpsVantagemLinha] = []
    for item in itens or []:
        if not isinstance(item, dict):
            continue
        nome = str(item.get("nome") or "").strip()
        if nome:
            saida.append(GurpsVantagemLinha(nome=nome[:500], custo=_int(item, "custo")))
    return saida


def _desvantagens(itens: Any) -> list[GurpsDesvantagemLinha]:
    saida: list[GurpsDesvantagemLinha] = []
    for item in itens or []:
        if not isinstance(item, dict):
            continue
        nome = str(item.get("nome") or "").strip()
        if nome:
            saida.append(
                GurpsDesvantagemLinha(nome=nome[:500], custo=_int(item, "custo"))
            )
    return saida


def mapear_bestiario_para_create(
    slug: str,
    *,
    nome_override: str | None = None,
    base_slug: str | None = None,
) -> GurpsPersonagemCreate:
    entrada = obter_bestiario_por_slug(slug)
    if not entrada:
        raise DadosInvalidos("Criatura não encontrada no bestiário")
    modelo = bool(entrada.get("modelo") or entrada.get("classe") == "Modelo")
    if modelo:
        if not entrada.get("importavel"):
            raise DadosInvalidos(
                "Este item é um modelo do livro e precisa de uma ficha base"
            )
        base = _base_do_modelo(entrada, base_slug)
        entrada = _aplicar_modelo(entrada, base)
        entrada["bestiario_base"] = base.get("slug")
    elif not entrada.get("importavel"):
        raise DadosInvalidos(
            "Este item é um modelo do livro e precisa de uma ficha base"
        )

    nome = (nome_override or entrada.get("nome") or "").strip()
    if modelo and not nome_override:
        nome = str(obter_bestiario_por_slug(slug).get("nome") or nome).strip()
    if not nome:
        raise DadosInvalidos("Entrada do bestiário sem nome")

    ataques = entrada.get("ataques") if isinstance(entrada.get("ataques"), list) else []
    primeiro = ataques[0] if ataques and isinstance(ataques[0], dict) else {}
    dano = str(primeiro.get("dano") or "").strip() or None
    nh = primeiro.get("nh")

    vb = entrada.get("vb")
    try:
        velocidade = Decimal(str(vb if vb is not None else 5))
    except Exception:
        velocidade = Decimal("5.00")

    extras = {
        "bestiario_slug": slug,
        "bestiario_fonte": "gurps_bestiario1",
        "pagina": obter_bestiario_por_slug(slug).get("pagina"),
        "rd": _int(entrada, "rd"),
        "rd_natural": _int(entrada, "rd"),
        "ataques": ataques,
        "arma": {
            "golp": dano or "",
            "bal": dano or "",
            "nh": str(nh or ""),
        },
    }
    if modelo:
        extras["bestiario_modelo"] = True
        extras["bestiario_base"] = entrada.get("bestiario_base")

    return GurpsPersonagemCreate(
        tipo="monstro",
        nome=nome[:120],
        conceito=str(obter_bestiario_por_slug(slug).get("classe") or "Monstro")[:200],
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
        vantagens=_vantagens(entrada.get("vantagens")),
        desvantagens=_desvantagens(entrada.get("desvantagens")),
        pericias=_pericias(entrada),
        extras=extras,
    )
