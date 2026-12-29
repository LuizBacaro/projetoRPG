"""Turno de domínio HA: ações da p. 324, sem copiar o texto do livro."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

from app.games.tormenta.rules.dominios_t20 import (
    catalogo_dominios,
    nivel_maximo_terreno,
)
from app.shared.exceptions.custom_exceptions import DadosInvalidos

_CORTES = ["inexistente", "pobre", "comum", "rica"]
_POPS = ["odiado", "impopular", "tolerado", "popular", "adorado"]
_ACOES = {
    "aumentar_corte",
    "construir",
    "convocar_camponeses",
    "extorquir",
    "festival",
    "financas",
    "governar",
    "recrutar_tropas",
}


def _por_slug(itens: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    return {
        str(item.get("slug") or "").strip(): item
        for item in itens
        if str(item.get("slug") or "").strip()
    }


def custo_lo(texto: Any) -> int:
    bruto = str(texto or "")
    achado = re.search(r"(\d+)", bruto)
    return int(achado.group(1)) if achado else 0


def _passo(lista: List[str], atual: str, delta: int) -> str:
    if atual not in lista:
        return atual
    idx = max(0, min(len(lista) - 1, lista.index(atual) + delta))
    return lista[idx]


def _acoes_do_turno(turno: Dict[str, Any]) -> List[Dict[str, Any]]:
    itens = turno.get("itens")
    if isinstance(itens, list) and itens:
        return [dict(x) for x in itens if isinstance(x, dict)]
    if turno.get("acao"):
        return [dict(turno)]
    return []


def _limite_acoes(corte: str) -> int:
    cortes = _por_slug(catalogo_dominios()["cortes"])
    extra = 1 if bool((cortes.get(corte) or {}).get("acao_extra")) else 0
    return 2 + extra


def tropas_atuais(turnos: List[Dict[str, Any]] | None) -> Dict[str, int]:
    for turno in reversed(list(turnos or [])):
        tropas = turno.get("tropas") if isinstance(turno, dict) else None
        if isinstance(tropas, dict):
            return {
                str(k): int(v)
                for k, v in tropas.items()
                if str(k).strip() and int(v or 0) > 0
            }
    return {}


def aplicar_turno_dominio(
    estado: Dict[str, Any], turno: Dict[str, Any]
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Aplica um turno. Sem `acao`/`itens`, só registra o texto legado."""
    registro = {
        "acoes": str(turno.get("acoes") or "").strip()[:500],
        "nota": str(turno.get("nota") or "").strip()[:500],
    }
    acoes = _acoes_do_turno(turno)
    if not acoes:
        return dict(estado), registro

    if len(acoes) > _limite_acoes(str(estado.get("corte") or "inexistente")):
        raise DadosInvalidos("O turno excede o número de ações de domínio")

    cat = catalogo_dominios()
    construcoes_cat = _por_slug(cat["construcoes"])
    unidades_cat = _por_slug(cat["unidades"])
    novo = dict(estado)
    novo["construcoes"] = list(estado.get("construcoes") or [])
    tropas = dict(estado.get("tropas") or tropas_atuais(estado.get("turnos")))
    governou = False
    aplicadas: List[Dict[str, Any]] = []

    for bruto in acoes:
        slug = str(bruto.get("acao") or "").strip()
        if slug not in _ACOES:
            raise DadosInvalidos("Ação de domínio desconhecida")
        sucesso = bool(bruto.get("sucesso"))
        item_reg: Dict[str, Any] = {"acao": slug, "sucesso": sucesso}

        if slug == "governar":
            if governou:
                raise DadosInvalidos("Governar só pode ser feita uma vez por turno")
            governou = True
            proximo = int(novo.get("nivel") or 1) + 1
            custo = 5 * proximo
            _gastar(novo, custo)
            item_reg["custo_lo"] = custo
            if sucesso:
                maximo = nivel_maximo_terreno(
                    str(novo.get("terreno") or ""),
                    rio_ou_mar=bool(novo.get("rio_ou_mar")),
                    natureza=bool(novo.get("raca_natureza")),
                    subterraneo_racial=bool(novo.get("raca_subterraneo")),
                )
                if bool(novo.get("mistico")):
                    terrenos = _por_slug(cat["terrenos"])
                    potencial = int(
                        (terrenos.get(str(novo.get("terreno") or "")) or {}).get(
                            "potencial_magico"
                        )
                        or maximo
                    )
                    if bool(novo.get("elemento_mistico")):
                        potencial += 1
                    maximo = min(7, potencial)
                if proximo > maximo:
                    raise DadosInvalidos("O domínio já está no nível máximo do terreno")
                novo["nivel"] = proximo

        elif slug == "construir":
            const_slug = str(bruto.get("construcao") or "").strip()
            obra = construcoes_cat.get(const_slug)
            if not obra:
                raise DadosInvalidos("Construção de domínio desconhecida")
            custo = custo_lo(obra.get("custo"))
            _gastar(novo, custo)
            item_reg["construcao"] = const_slug
            item_reg["custo_lo"] = custo
            if sucesso and const_slug not in novo["construcoes"]:
                limite = 3 * int(novo.get("nivel") or 1)
                if len(novo["construcoes"]) >= limite:
                    raise DadosInvalidos("O domínio excede o máximo de construções")
                novo["construcoes"].append(const_slug)

        elif slug == "recrutar_tropas":
            unidade = str(bruto.get("unidade") or "").strip()
            tropa = unidades_cat.get(unidade)
            if not tropa or unidade == "camponeses":
                raise DadosInvalidos("Unidade militar desconhecida")
            precisa = str(tropa.get("construcao") or "").strip()
            if precisa and precisa not in novo["construcoes"]:
                raise DadosInvalidos("Falta a construção correspondente da unidade")
            qtd = int(bruto.get("quantidade") or 1)
            if qtd < 1 or qtd > int(novo.get("nivel") or 1):
                raise DadosInvalidos(
                    "A quantidade recrutada deve caber no nível do domínio"
                )
            custo = int(tropa.get("custo_lo") or 0) * qtd
            _gastar(novo, custo)
            tropas[unidade] = int(tropas.get(unidade) or 0) + qtd
            item_reg["unidade"] = unidade
            item_reg["quantidade"] = qtd
            item_reg["custo_lo"] = custo

        elif slug == "convocar_camponeses":
            _gastar(novo, 1)
            qtd = int(bruto.get("quantidade") or 0)
            if qtd < 0 or qtd > 6:
                raise DadosInvalidos("Camponeses convocados devem ficar entre 0 e 6")
            if qtd:
                tropas["camponeses"] = int(tropas.get("camponeses") or 0) + qtd
            novo["popularidade"] = _passo(
                _POPS, str(novo.get("popularidade") or "tolerado"), -1
            )
            item_reg["quantidade"] = qtd
            item_reg["custo_lo"] = 1

        elif slug == "festival":
            _gastar(novo, 1)
            item_reg["custo_lo"] = 1
            if sucesso:
                novo["popularidade"] = _passo(
                    _POPS, str(novo.get("popularidade") or "tolerado"), 1
                )

        elif slug == "extorquir":
            item_reg["custo_lo"] = 0
            if sucesso:
                ganho = int(bruto.get("ganho_lo") or 0)
                if ganho < 0:
                    raise DadosInvalidos("Ganho de extorsão inválido")
                novo["tesouro_lo"] = int(novo.get("tesouro_lo") or 0) + ganho
                novo["popularidade"] = _passo(
                    _POPS, str(novo.get("popularidade") or "tolerado"), -1
                )
                item_reg["ganho_lo"] = ganho

        elif slug == "aumentar_corte":
            direcao = str(bruto.get("direcao") or "aumentar").strip() or "aumentar"
            custo = 1 if direcao == "aumentar" else 0
            _gastar(novo, custo)
            item_reg["direcao"] = direcao
            item_reg["custo_lo"] = custo
            if sucesso:
                delta = 1 if direcao == "aumentar" else -1
                novo["corte"] = _passo(
                    _CORTES, str(novo.get("corte") or "inexistente"), delta
                )

        elif slug == "financas":
            item_reg["custo_lo"] = 0

        aplicadas.append(item_reg)

    nomes = ", ".join(a["acao"] for a in aplicadas)
    registro["acoes"] = registro["acoes"] or nomes
    registro["itens"] = aplicadas
    registro["tropas"] = tropas
    novo["tropas"] = tropas
    return novo, registro


def _gastar(estado: Dict[str, Any], custo: int) -> None:
    if custo <= 0:
        return
    tesouro = int(estado.get("tesouro_lo") or 0)
    if tesouro < custo:
        raise DadosInvalidos("Tesouro insuficiente para a ação de domínio")
    estado["tesouro_lo"] = tesouro - custo
