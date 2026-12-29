"""Regras mecânicas de Domínios de Heróis de Arton (HA-8h)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

from app.shared.exceptions.custom_exceptions import DadosInvalidos

_DATA = Path(__file__).resolve().parent.parent / "data" / "dominios_herois_arton.json"


@lru_cache(maxsize=1)
def catalogo_dominios() -> Dict[str, Any]:
    if not _DATA.is_file():
        return {
            "terrenos": [],
            "modificadores_terreno": [],
            "cortes": [],
            "popularidades": [],
            "construcoes": [],
            "acoes_turno": [],
            "unidades": [],
        }
    doc = json.loads(_DATA.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        return {
            "terrenos": [],
            "modificadores_terreno": [],
            "cortes": [],
            "popularidades": [],
            "construcoes": [],
            "acoes_turno": [],
            "unidades": [],
        }
    return {
        "terrenos": [
            dict(r) for r in (doc.get("terrenos") or []) if isinstance(r, dict)
        ],
        "modificadores_terreno": [
            dict(r)
            for r in (doc.get("modificadores_terreno") or [])
            if isinstance(r, dict)
        ],
        "cortes": [dict(r) for r in (doc.get("cortes") or []) if isinstance(r, dict)],
        "popularidades": [
            dict(r) for r in (doc.get("popularidades") or []) if isinstance(r, dict)
        ],
        "construcoes": [
            dict(r) for r in (doc.get("construcoes") or []) if isinstance(r, dict)
        ],
        "acoes_turno": [
            dict(r) for r in (doc.get("acoes_turno") or []) if isinstance(r, dict)
        ],
        "unidades": [
            dict(r) for r in (doc.get("unidades") or []) if isinstance(r, dict)
        ],
    }


def _por_slug(itens: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    return {
        str(item.get("slug") or "").strip(): item
        for item in itens
        if str(item.get("slug") or "").strip()
    }


def nivel_maximo_terreno(
    terreno: str,
    *,
    rio_ou_mar: bool = False,
    natureza: bool = False,
    subterraneo_racial: bool = False,
) -> int:
    item = _por_slug(catalogo_dominios()["terrenos"]).get(str(terreno or "").strip())
    if not item:
        raise DadosInvalidos("Terreno de domínio desconhecido")
    maximo = int(item.get("nivel_maximo") or 1)
    if natureza and item.get("nivel_maximo_natureza") is not None:
        maximo = int(item["nivel_maximo_natureza"])
    if subterraneo_racial and item.get("nivel_maximo_subterraneo") is not None:
        maximo = int(item["nivel_maximo_subterraneo"])
    if rio_ou_mar:
        maximo += 1
    return max(1, min(7, maximo))


def validar_dominio_payload(dados: Dict[str, Any]) -> Dict[str, Any]:
    cat = catalogo_dominios()
    terrenos = _por_slug(cat["terrenos"])
    cortes = _por_slug(cat["cortes"])
    pops = _por_slug(cat["popularidades"])
    construcoes = _por_slug(cat["construcoes"])

    nome = str(dados.get("nome") or "").strip()
    if not nome:
        raise DadosInvalidos("Nome do domínio é obrigatório")
    terreno = str(dados.get("terreno") or "").strip()
    if terreno not in terrenos:
        raise DadosInvalidos("Terreno de domínio desconhecido")
    corte = str(dados.get("corte") or "inexistente").strip() or "inexistente"
    if corte not in cortes:
        raise DadosInvalidos("Corte de domínio desconhecida")
    mistico = bool(dados.get("mistico"))
    popularidade = str(dados.get("popularidade") or "tolerado").strip() or "tolerado"
    if not mistico and popularidade not in pops:
        raise DadosInvalidos("Popularidade de domínio desconhecida")
    rio_ou_mar = bool(dados.get("rio_ou_mar"))
    natureza = bool(dados.get("raca_natureza"))
    subterraneo_racial = bool(dados.get("raca_subterraneo"))
    try:
        nivel = int(dados.get("nivel") or 1)
        tesouro = int(dados.get("tesouro_lo") or 0)
        fortificacao = int(dados.get("fortificacao") or 0)
    except (TypeError, ValueError) as exc:
        raise DadosInvalidos("Números do domínio inválidos") from exc
    maximo = nivel_maximo_terreno(
        terreno,
        rio_ou_mar=rio_ou_mar,
        natureza=natureza,
        subterraneo_racial=subterraneo_racial,
    )
    if mistico:
        potencial = int(terrenos[terreno].get("potencial_magico") or maximo)
        if bool(dados.get("elemento_mistico")):
            potencial += 1
        maximo = min(7, potencial)
    if nivel < 1 or nivel > maximo:
        raise DadosInvalidos(f"Nível do domínio deve ficar entre 1 e {maximo}")
    if tesouro < 0:
        raise DadosInvalidos("Tesouro do domínio não pode ser negativo")
    if fortificacao < 0:
        raise DadosInvalidos("Fortificação do domínio não pode ser negativa")

    escolhidas = dados.get("construcoes") or []
    if not isinstance(escolhidas, list):
        raise DadosInvalidos("Construções do domínio inválidas")
    limite = 3 * nivel
    if len(escolhidas) > limite:
        raise DadosInvalidos("O domínio excede o máximo de construções")
    saida_const: List[str] = []
    vistos: set[str] = set()
    grupos_misticos = {"misticismo", "religiao"}
    for bruto in escolhidas:
        slug = str(bruto or "").strip()
        if not slug or slug in vistos:
            continue
        item = construcoes.get(slug)
        if not item:
            raise DadosInvalidos("Construção de domínio desconhecida")
        if mistico and str(item.get("grupo") or "") not in grupos_misticos:
            raise DadosInvalidos(
                "Domínio místico só aceita construções de Misticismo ou Religião"
            )
        vistos.add(slug)
        saida_const.append(slug)

    return {
        "nome": nome[:120],
        "terreno": terreno,
        "corte": corte,
        "popularidade": None if mistico else popularidade,
        "nivel": nivel,
        "tesouro_lo": tesouro,
        "fortificacao": fortificacao,
        "mistico": mistico,
        "rio_ou_mar": rio_ou_mar,
        "elemento_mistico": bool(dados.get("elemento_mistico")),
        "raca_natureza": natureza,
        "raca_subterraneo": subterraneo_racial,
        "construcoes": saida_const,
        "regente_nome": str(dados.get("regente_nome") or "").strip()[:120] or None,
    }
