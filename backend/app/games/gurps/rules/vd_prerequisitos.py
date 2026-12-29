"""Pré-requisitos mecânicos de vantagens/desvantagens GURPS 4E (Personagens)."""

from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

_CATALOGO_PATH = (
    Path(__file__).resolve().parent.parent / "catalogs" / "gurps_vd_prerequisitos.json"
)


def _norm(texto: str | None) -> str:
    bruto = unicodedata.normalize("NFKD", str(texto or ""))
    sem_acento = "".join(c for c in bruto if not unicodedata.combining(c))
    return " ".join(sem_acento.casefold().split())


def _nomes(itens: Iterable[dict] | None) -> list[str]:
    saida: list[str] = []
    for item in itens or []:
        nome = str((item or {}).get("nome", "")).strip()
        if nome:
            saida.append(nome)
    return saida


def _tem_nome(nomes: Iterable[str], candidatos: Iterable[str]) -> bool:
    alvo = {_norm(c) for c in candidatos if c}
    for nome in nomes:
        n = _norm(nome)
        if n in alvo:
            return True
        if any(n.startswith(a + " ") or n.startswith(a + "(") for a in alvo):
            return True
    return False


def _tem_trecho(nomes: Iterable[str], trechos: Iterable[str]) -> bool:
    needles = [_norm(t) for t in trechos if t]
    return any(any(n in _norm(nome) for n in needles) for nome in nomes)


@lru_cache(maxsize=1)
def carregar_prerequisitos_vd() -> dict[str, Any]:
    with open(_CATALOGO_PATH, encoding="utf-8") as f:
        return json.load(f)


def _buscar_regra(nome: str, bloco: str) -> dict[str, Any] | None:
    regras = carregar_prerequisitos_vd().get(bloco) or {}
    n = _norm(nome)
    for chave, regra in regras.items():
        k = _norm(chave)
        if n == k or n.startswith(k + " ") or n.startswith(k + "("):
            return regra if isinstance(regra, dict) else None
    return None


def _regra_por_nome(nome: str) -> dict[str, Any] | None:
    return _buscar_regra(nome, "vantagens") or _buscar_regra(nome, "desvantagens")


def resumo_prerequisito_vd(nome: str) -> str | None:
    regra = _regra_por_nome(nome)
    if not regra:
        return None
    subtipos = regra.get("subtipos") or {}
    n = _norm(nome)
    if "agua" in n or "aquatico" in n:
        return (subtipos.get("agua") or {}).get("resumo") or regra.get("resumo")
    if "(ar)" in n or n.endswith(" ar") or " ampliado ar" in n:
        return (subtipos.get("ar") or {}).get("resumo") or regra.get("resumo")
    if "espaco" in n:
        return (subtipos.get("espaco") or {}).get("resumo") or regra.get("resumo")
    resumo = regra.get("resumo")
    return str(resumo) if resumo else None


def anexar_prerequisitos_vd_ao_catalogo(catalogo: dict[str, Any]) -> None:
    """Acrescenta `pre_requisitos_resumo` nos itens de vantagem do catálogo da ficha."""
    for chave in ("vantagens", "desvantagens"):
        for item in catalogo.get(chave) or []:
            if not isinstance(item, dict):
                continue
            resumo = resumo_prerequisito_vd(str(item.get("nome") or ""))
            if resumo:
                item["pre_requisitos_resumo"] = resumo


def _checar_atributos(
    nome: str, regra: dict[str, Any], attrs: dict[str, int]
) -> list[str]:
    erros: list[str] = []
    minimos = regra.get("atributos_minimos") or {}
    rotulos = {"st": "ST", "dx": "DX", "iq": "IQ", "ht": "HT"}
    for chave, minimo in minimos.items():
        atual = int(attrs.get(chave, 0) or 0)
        if atual < int(minimo):
            erros.append(f"{nome} requer {rotulos.get(chave, chave.upper())} {minimo}+")
    maximos = regra.get("atributos_maximos") or {}
    for chave, maximo in maximos.items():
        atual = int(attrs.get(chave, 0) or 0)
        if atual > int(maximo):
            erros.append(
                f"{nome} exige {rotulos.get(chave, chave.upper())} {maximo} ou menos"
            )
    return erros


def _checar_exige_vantagens(
    nome: str, exigidas: Iterable[str], vantagens: list[str]
) -> list[str]:
    faltando = [v for v in exigidas if not _tem_nome(vantagens, [v])]
    if not faltando:
        return []
    return [f"{nome} requer {', '.join(faltando)}"]


def _checar_um_de(
    nome: str,
    opcoes: list[dict[str, Any]],
    vantagens: list[str],
    desvantagens: list[str],
) -> list[str]:
    if not opcoes:
        return []
    for opcao in opcoes:
        if _tem_nome(vantagens, opcao.get("vantagens") or []):
            return []
        if _tem_nome(desvantagens, opcao.get("desvantagens") or []):
            return []
        trechos = opcao.get("tracos_contem") or []
        if trechos and (
            _tem_trecho(vantagens, trechos) or _tem_trecho(desvantagens, trechos)
        ):
            return []
    rotulos: list[str] = []
    for opcao in opcoes:
        rotulos.extend(opcao.get("vantagens") or [])
        rotulos.extend(opcao.get("desvantagens") or [])
        if opcao.get("tracos_contem"):
            rotulos.append("Aquático")
    return [f"{nome} requer {' ou '.join(rotulos)}"]


def _subtipo_deslocamento(nome: str) -> str | None:
    n = _norm(nome)
    if "deslocamento ampliado" not in n:
        return None
    if "agua" in n:
        return "agua"
    if "espaco" in n:
        return "espaco"
    if "(ar)" in n or n.endswith(" ar") or " ampliado ar" in n:
        return "ar"
    return None


def validar_pre_requisitos_vd(
    *,
    vantagens: Iterable[dict] | None,
    desvantagens: Iterable[dict] | None,
    st_valor: int,
    dx_valor: int,
    iq_valor: int,
    ht_valor: int,
) -> list[str]:
    nomes_v = _nomes(vantagens)
    nomes_d = _nomes(desvantagens)
    attrs = {
        "st": int(st_valor or 0),
        "dx": int(dx_valor or 0),
        "iq": int(iq_valor or 0),
        "ht": int(ht_valor or 0),
    }
    erros: list[str] = []
    for nome in nomes_v:
        regra = _regra_por_nome(nome)
        if not regra:
            continue
        erros.extend(_checar_atributos(nome, regra, attrs))
        erros.extend(
            _checar_exige_vantagens(nome, regra.get("exige_vantagens") or [], nomes_v)
        )
        erros.extend(
            _checar_um_de(nome, regra.get("exige_um_de") or [], nomes_v, nomes_d)
        )
        incompat = regra.get("incompativel_com_vantagens") or []
        if incompat and _tem_nome(nomes_v, incompat):
            erros.append(f"{nome} já inclui {', '.join(incompat)}; não compre as duas")
        incompat_d = regra.get("incompativel_com_desvantagens") or []
        if incompat_d and _tem_nome(nomes_d, incompat_d):
            erros.append(
                f"{nome} é incompatível com {', '.join(incompat_d)}; não compre as duas"
            )
        subtipo = _subtipo_deslocamento(nome)
        if subtipo:
            sub = (regra.get("subtipos") or {}).get(subtipo) or {}
            erros.extend(
                _checar_exige_vantagens(nome, sub.get("exige_vantagens") or [], nomes_v)
            )
            erros.extend(_checar_um_de(nome, sub.get("um_de") or [], nomes_v, nomes_d))
    for nome in nomes_d:
        regra = _buscar_regra(nome, "desvantagens")
        if not regra:
            continue
        erros.extend(_checar_atributos(nome, regra, attrs))
        incompat_d = regra.get("incompativel_com_desvantagens") or []
        if incompat_d and _tem_nome(nomes_d, incompat_d):
            erros.append(
                f"{nome} é incompatível com {', '.join(incompat_d)}; não compre as duas"
            )
        incompat_v = regra.get("incompativel_com_vantagens") or []
        if incompat_v and _tem_nome(nomes_v, incompat_v):
            erros.append(
                f"{nome} é incompatível com {', '.join(incompat_v)}; não compre as duas"
            )
    return erros
