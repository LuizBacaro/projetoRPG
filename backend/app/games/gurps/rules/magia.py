"""Regras de grimório e conjuração GURPS 4E (Magia do Basic Set)."""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Iterable

from app.games.gurps.catalogs.fantasy_catalog import carregar_catalogo_fantasy
from app.games.gurps.catalogs.magias_catalog import listar_magias, obter_magia_por_nome


def normalizar_nome_magia(texto: str | None) -> str:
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
    alvo = {normalizar_nome_magia(c) for c in candidatos if c}
    for nome in nomes:
        n = normalizar_nome_magia(nome)
        if n in alvo:
            return True
        if any(n.startswith(a + " ") or n.startswith(a + "(") for a in alvo):
            return True
    return False


def nivel_aptidao_magica(
    vantagens: Iterable[dict] | None,
    extras: dict[str, Any] | None = None,
) -> int | None:
    """Devolve o nível de Aptidão Mágica, ou None se o personagem não for mago."""
    melhor: int | None = None
    for item in vantagens or []:
        nivel = _nivel_magery_em_texto(
            str((item or {}).get("nome") or ""),
            custo=(item or {}).get("custo"),
        )
        if nivel is None:
            continue
        melhor = nivel if melhor is None else max(melhor, nivel)

    extras = extras if isinstance(extras, dict) else {}
    raca_slug = str(extras.get("raca_aplicada") or extras.get("raca") or "").strip()
    if raca_slug:
        for raca in carregar_catalogo_fantasy().get("racas") or []:
            if str(raca.get("slug") or "") != raca_slug:
                continue
            for traco in raca.get("tracos") or []:
                nivel = _nivel_magery_em_texto(str(traco), custo=None)
                if nivel is None:
                    continue
                melhor = nivel if melhor is None else max(melhor, nivel)
    return melhor


def _nivel_magery_em_texto(nome: str, custo: Any) -> int | None:
    n = normalizar_nome_magia(nome)
    if not n.startswith("aptidao magica"):
        return None
    mais = re.search(r"\+\s*(\d+)", nome)
    if mais:
        return int(mais.group(1))
    nivel_nome = re.search(r"aptidao magica\s+(\d+)", n)
    if nivel_nome:
        return int(nivel_nome.group(1))
    try:
        custo_n = int(custo)
    except (TypeError, ValueError):
        return 0
    if custo_n <= 5:
        return 0
    return max(0, (custo_n - 5) // 10)


def _magias_conhecidas(magias: Iterable[dict] | None) -> list[dict[str, Any]]:
    saida = []
    for item in magias or []:
        nome = str((item or {}).get("nome") or "").strip()
        if nome:
            saida.append(dict(item))
    return saida


def _contar_escola(magias: list[dict[str, Any]], escola: str) -> int:
    alvo = normalizar_nome_magia(escola)
    total = 0
    for mag in magias:
        cat = obter_magia_por_nome(str(mag.get("nome") or ""))
        if cat and normalizar_nome_magia(cat.get("escola")) == alvo:
            total += 1
    return total


def _escolas_distintas(magias: list[dict[str, Any]]) -> int:
    escolas = set()
    for mag in magias:
        cat = obter_magia_por_nome(str(mag.get("nome") or ""))
        if cat and cat.get("escola"):
            escolas.add(normalizar_nome_magia(cat.get("escola")))
    return len(escolas)


def validar_pre_requisitos_magias(
    *,
    magias: Iterable[dict] | None,
    vantagens: Iterable[dict] | None,
    extras: dict[str, Any] | None = None,
    iq: int = 10,
) -> list[str]:
    conhecidas = _magias_conhecidas(magias)
    if not conhecidas:
        return []

    erros: list[str] = []
    magery = nivel_aptidao_magica(vantagens, extras)
    if magery is None:
        erros.append("Sem Aptidão Mágica o personagem não aprende magia nesta mesa.")
        return erros

    nomes_vantagens = _nomes(vantagens)
    nomes_magias = [str(m.get("nome") or "") for m in conhecidas]
    catalogo_nomes = sorted(
        (str(item.get("nome") or "") for item in listar_magias()),
        key=lambda n: len(n),
        reverse=True,
    )

    for mag in conhecidas:
        nome = str(mag.get("nome") or "").strip()
        cat = obter_magia_por_nome(nome)
        if not cat:
            continue
        pre = str(cat.get("pre_requisitos") or "").strip()
        if not pre:
            continue
        erros.extend(
            _erros_prereq_magia(
                nome_magia=nome,
                pre=pre,
                magery=magery,
                iq=iq,
                nomes_magias=nomes_magias,
                nomes_vantagens=nomes_vantagens,
                magias=conhecidas,
                catalogo_nomes=catalogo_nomes,
            )
        )
    return erros


def _erros_prereq_magia(
    *,
    nome_magia: str,
    pre: str,
    magery: int,
    iq: int,
    nomes_magias: list[str],
    nomes_vantagens: list[str],
    magias: list[dict[str, Any]],
    catalogo_nomes: list[str],
) -> list[str]:
    erros: list[str] = []
    texto = pre
    npre = normalizar_nome_magia(pre)

    mag_req = re.search(r"aptidao magica(?:\s+(\d+))?", npre)
    if mag_req:
        minimo = int(mag_req.group(1) or 0)
        if magery < minimo:
            erros.append(f"{nome_magia} exige Aptidão Mágica {minimo}+.")

    iq_req = re.search(r"\biq\s*(\d+)\+", npre)
    if iq_req and int(iq) < int(iq_req.group(1)):
        erros.append(f"{nome_magia} exige IQ {iq_req.group(1)}+.")

    if "empatia" in npre and "aptidao magica" in npre and " ou " in npre:
        if magery < 1 and not _tem_nome(nomes_vantagens, ["Empatia"]):
            erros.append(f"{nome_magia} exige Aptidão Mágica 1 ou Empatia.")

    outras = re.search(r"(\d+)\s+outras magicas", npre)
    if outras:
        qtd = int(outras.group(1))
        if max(0, len(nomes_magias) - 1) < qtd:
            erros.append(f"{nome_magia} exige {qtd} outras mágicas.")

    escola_outras = re.search(r"(\d+)\s+outras magicas de ([a-z ]+)", npre)
    if escola_outras:
        qtd = int(escola_outras.group(1))
        escola = escola_outras.group(2).strip()
        if _contar_escola(magias, escola) - 1 < qtd:
            erros.append(
                f"{nome_magia} exige no mínimo {qtd} outras mágicas de {escola.title()}."
            )

    escola_min = re.search(r"no minimo (\d+) magicas d[oa] ([a-z ]+)", npre)
    if escola_min:
        qtd = int(escola_min.group(1))
        escola = escola_min.group(2).strip()
        if _contar_escola(magias, escola) < qtd:
            erros.append(
                f"{nome_magia} exige no mínimo {qtd} mágicas de {escola.title()}."
            )

    escola_n = re.search(r"(\d+) magicas d[oa] ([a-z ]+)", npre)
    if escola_n and not escola_min:
        qtd = int(escola_n.group(1))
        escola = escola_n.group(2).strip()
        if _contar_escola(magias, escola) < qtd:
            erros.append(f"{nome_magia} exige {qtd} mágicas de {escola.title()}.")

    if "10 escolas" in npre and _escolas_distintas(magias) < 10:
        erros.append(f"{nome_magia} exige mágicas de 10 escolas diferentes.")

    if "duas magicas do tipo localizar" in npre:
        qtd_loc = sum(
            1 for n in nomes_magias if normalizar_nome_magia(n).startswith("localizar ")
        )
        if qtd_loc < 2:
            erros.append(f"{nome_magia} exige pelo menos duas mágicas Localizar.")

    restantes = npre
    for cat_nome in catalogo_nomes:
        chave = normalizar_nome_magia(cat_nome)
        if chave and chave in restantes:
            if not _tem_nome(nomes_magias, [cat_nome]):
                # "ou" : Inabilidade ou Apressar / Terra para Pedra ou 4 mágicas
                if " ou " in npre:
                    continue
                erros.append(f"{nome_magia} exige {cat_nome}.")
            restantes = restantes.replace(chave, " ")

    if " ou " in npre:
        alternativas = [
            cat_nome
            for cat_nome in catalogo_nomes
            if normalizar_nome_magia(cat_nome) in npre
        ]
        if alternativas and not any(
            _tem_nome(nomes_magias, [alt]) for alt in alternativas
        ):
            # Pedra para Terra: Terra para Pedra ou 4 mágicas da Terra
            if escola_n:
                pass
            else:
                erros.append(
                    f"{nome_magia} exige uma destas: {', '.join(alternativas)}."
                )

    # silence unused
    _ = texto
    return erros


def modificador_mana(mana_nivel: str | None) -> int:
    nivel = str(mana_nivel or "").strip().lower()
    if nivel == "baixo":
        return -5
    return 0


def mana_impede_conjuracao(mana_nivel: str | None) -> bool:
    return str(mana_nivel or "").strip().lower() == "nenhum"


def mana_permite_leigo(mana_nivel: str | None) -> bool:
    return str(mana_nivel or "").strip().lower() in {"alto", "muito_alto"}


def custo_energia_efetivo(custo_base: int, nh_para_custo: int) -> int:
    custo = max(0, int(custo_base))
    nh = int(nh_para_custo)
    reducao = 0
    if nh >= 15:
        reducao += 1
    if nh >= 20:
        reducao += 1
    if nh > 20:
        reducao += (nh - 20) // 5
    return max(0, custo - reducao)


def custo_apos_resultado(
    *,
    custo_efetivo: int,
    sucesso: bool,
    sucesso_decisivo: bool,
    falha_critica: bool,
    informacao: bool,
    mana_nivel: str | None,
) -> int:
    if sucesso_decisivo:
        return 0
    if sucesso:
        return max(0, int(custo_efetivo))
    falha_como_critica = falha_critica or (
        str(mana_nivel or "").strip().lower() == "muito_alto"
    )
    if falha_como_critica or informacao:
        return max(0, int(custo_efetivo))
    return 1 if int(custo_efetivo) > 0 else 0
