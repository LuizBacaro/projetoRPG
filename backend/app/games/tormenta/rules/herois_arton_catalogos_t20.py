"""Catálogos mecânicos restantes de Heróis de Arton (capangas, veículos, HA-8)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.shared.exceptions.custom_exceptions import DadosInvalidos

_DATA = Path(__file__).resolve().parent.parent / "data"


def _ler(nome: str) -> Dict[str, Any]:
    path = _DATA / nome
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=1)
def catalogo_capangas() -> Dict[str, Any]:
    doc = _ler("capangas_herois_arton.json")
    return {
        "regras": dict(doc.get("regras") or {}),
        "itens": [dict(r) for r in (doc.get("itens") or []) if isinstance(r, dict)],
    }


@lru_cache(maxsize=1)
def catalogo_veiculos() -> Dict[str, Any]:
    doc = _ler("veiculos_herois_arton.json")
    return {
        "regras": dict(doc.get("regras") or {}),
        "itens": [dict(r) for r in (doc.get("itens") or []) if isinstance(r, dict)],
    }


@lru_cache(maxsize=1)
def _complicacoes_doc() -> Dict[str, Any]:
    return _ler("complicacoes_herois_arton.json")


def listar_complicacoes(classe: Optional[str] = None) -> Dict[str, Any]:
    doc = _complicacoes_doc()
    gerais = [dict(r) for r in (doc.get("gerais") or []) if isinstance(r, dict)]
    por_classe = (
        doc.get("por_classe") if isinstance(doc.get("por_classe"), dict) else {}
    )
    slug = str(classe or "").strip().lower()
    especificas: List[Dict[str, Any]] = []
    if slug:
        especificas = [
            dict(r) for r in (por_classe.get(slug) or []) if isinstance(r, dict)
        ]
    return {
        "gerais": gerais,
        "por_classe": especificas,
        "classes": sorted(por_classe.keys()),
    }


@lru_cache(maxsize=1)
def catalogo_regras_opcionais() -> Dict[str, Any]:
    doc = _ler("regras_opcionais_herois_arton.json")
    return {
        "modulos": [dict(r) for r in (doc.get("modulos") or []) if isinstance(r, dict)],
        "idades": [dict(r) for r in (doc.get("idades") or []) if isinstance(r, dict)],
        "papeis": [dict(r) for r in (doc.get("papeis") or []) if isinstance(r, dict)],
        "pratos": [dict(r) for r in (doc.get("pratos") or []) if isinstance(r, dict)],
    }


def slugs_modulos_regras_opcionais() -> set[str]:
    return {
        str(m.get("slug") or "").strip()
        for m in catalogo_regras_opcionais()["modulos"]
        if str(m.get("slug") or "").strip()
    }


def normalizar_regras_opcionais_ativas(slugs: Optional[List[str]]) -> List[str]:
    if slugs is None:
        return []
    permitidos = slugs_modulos_regras_opcionais()
    saida: List[str] = []
    vistos: set[str] = set()
    desconhecidos: List[str] = []
    for bruto in slugs:
        slug = str(bruto or "").strip().lower()
        if not slug or slug in vistos:
            continue
        if slug not in permitidos:
            desconhecidos.append(slug)
            continue
        vistos.add(slug)
        saida.append(slug)
    if desconhecidos:
        raise DadosInvalidos("Regra opcional desconhecida: " + ", ".join(desconhecidos))
    return saida


@lru_cache(maxsize=1)
def catalogo_efeitos_criticos() -> Dict[str, Any]:
    return _ler("efeitos_criticos_herois_arton.json")


@lru_cache(maxsize=1)
def catalogo_bases() -> Dict[str, Any]:
    doc = _ler("bases_herois_arton.json")
    return {
        "tipos": [dict(r) for r in (doc.get("tipos") or []) if isinstance(r, dict)],
        "portes": [dict(r) for r in (doc.get("portes") or []) if isinstance(r, dict)],
        "comodos": [dict(r) for r in (doc.get("comodos") or []) if isinstance(r, dict)],
        "mobilias": [
            dict(r) for r in (doc.get("mobilias") or []) if isinstance(r, dict)
        ],
    }


def _slugs(itens: List[Dict[str, Any]]) -> set[str]:
    return {
        str(item.get("slug") or "").strip()
        for item in itens
        if str(item.get("slug") or "").strip()
    }


def validar_base_ficha(ficha_json: Optional[Dict[str, Any]]) -> None:
    fj = dict(ficha_json or {})
    base = fj.get("base")
    if base in (None, "", {}):
        return
    if not isinstance(base, dict):
        raise DadosInvalidos("Base inválida na ficha")
    from app.games.tormenta.rules.regra_versao_t20 import (
        SUPLEMENTO_HEROIS_ARTON,
        game_suplemento_de_ficha,
    )

    if game_suplemento_de_ficha(fj) != SUPLEMENTO_HEROIS_ARTON:
        raise DadosInvalidos("Base exige o suplemento Heróis de Arton na ficha")
    cat = catalogo_bases()
    tipos = _slugs(cat["tipos"])
    portes = {
        str(p.get("slug") or ""): int(p.get("comodos_max") or 0) for p in cat["portes"]
    }
    comodos_ok = _slugs(cat["comodos"])
    mobilias_ok = _slugs(cat["mobilias"])
    tipo = str(base.get("tipo_slug") or "").strip()
    porte = str(base.get("porte_slug") or "").strip()
    if tipo and tipo not in tipos:
        raise DadosInvalidos("Tipo de base desconhecido")
    if porte and porte not in portes:
        raise DadosInvalidos("Porte de base desconhecido")
    try:
        seguranca = int(base.get("seguranca") or 0)
    except (TypeError, ValueError) as exc:
        raise DadosInvalidos("Segurança da base inválida") from exc
    if seguranca < 0 or seguranca > 20:
        raise DadosInvalidos("Segurança da base deve ficar entre 0 e 20")
    comodos = base.get("comodos") or []
    if not isinstance(comodos, list):
        raise DadosInvalidos("Cômodos da base inválidos")
    max_comodos = portes.get(porte, 15 if not porte else 0)
    if len(comodos) > max_comodos:
        raise DadosInvalidos("A base excede o número de cômodos do porte")
    vistos: set[str] = set()
    for item in comodos:
        if not isinstance(item, dict):
            raise DadosInvalidos("Cômodo inválido")
        slug = str(item.get("slug") or "").strip()
        if slug not in comodos_ok:
            raise DadosInvalidos("Cômodo desconhecido")
        if slug in vistos:
            raise DadosInvalidos("Cada cômodo só pode aparecer uma vez")
        vistos.add(slug)
        mobilias = item.get("mobilias")
        if mobilias is None and item.get("mobilia_slug"):
            mobilias = [item.get("mobilia_slug")]
        if mobilias is None:
            mobilias = []
        if not isinstance(mobilias, list):
            raise DadosInvalidos("Mobílias do cômodo inválidas")
        limite = 3 if slug == "sala_de_estar" else 1
        if len(mobilias) > limite:
            raise DadosInvalidos("Cada cômodo aceita uma mobília")
        usados: set[str] = set()
        for mob in mobilias:
            mob_slug = str(mob or "").strip()
            if not mob_slug:
                continue
            if mob_slug not in mobilias_ok:
                raise DadosInvalidos("Mobília desconhecida")
            if mob_slug in usados:
                raise DadosInvalidos("Mobília repetida no mesmo cômodo")
            usados.add(mob_slug)


@lru_cache(maxsize=1)
def catalogo_itens_inteligentes() -> Dict[str, Any]:
    return _ler("itens_inteligentes_herois_arton.json")


@lru_cache(maxsize=1)
def catalogo_maldicoes() -> Dict[str, Any]:
    doc = _ler("maldicoes_herois_arton.json")
    return {
        "armas": [dict(r) for r in (doc.get("armas") or []) if isinstance(r, dict)],
        "equipamentos": [
            dict(r) for r in (doc.get("equipamentos") or []) if isinstance(r, dict)
        ],
    }


def _faixa_severidade(severidade: int) -> str:
    doc = catalogo_efeitos_criticos()
    for faixa in doc.get("faixas_severidade") or []:
        if int(faixa.get("min") or 0) <= severidade <= int(faixa.get("max") or 0):
            return str(faixa.get("chave") or "")
    return "13"


def consultar_efeito_critico(
    tipo_dano: str, localizacao: str, severidade: int
) -> Dict[str, Any]:
    tipo = str(tipo_dano or "").strip().lower()
    local = str(localizacao or "").strip().lower()
    if local in {"perna_direita", "perna_esquerda"}:
        local = "perna"
    if local in {"braco_direito", "braco_esquerdo"}:
        local = "braco"
    aliases = {
        "corte": "corte",
        "impacto": "impacto",
        "perfuração": "perfuracao",
        "perfuracao": "perfuracao",
        "energia": "energia",
        "ácido": "energia",
        "acido": "energia",
        "eletricidade": "energia",
        "essência": "energia",
        "essencia": "energia",
        "fogo": "energia",
        "frio": "energia",
        "psíquico": "energia",
        "psiquico": "energia",
        "trevas": "energia",
    }
    tipo_chave = aliases.get(tipo)
    if not tipo_chave:
        raise DadosInvalidos("Tipo de dano inválido para efeito crítico")
    if local not in {"perna", "tronco", "braco", "cabeca"}:
        raise DadosInvalidos("Localização inválida para efeito crítico")
    sev = max(1, int(severidade or 1))
    chave = _faixa_severidade(sev)
    efeito = (
        ((catalogo_efeitos_criticos().get("efeitos") or {}).get(tipo_chave) or {}).get(
            local
        )
        or {}
    ).get(chave)
    if not efeito:
        raise DadosInvalidos("Efeito crítico não encontrado")
    return {
        "tipo_dano": tipo_chave,
        "localizacao": local,
        "severidade": sev,
        "faixa": chave,
        "efeito": efeito,
    }
