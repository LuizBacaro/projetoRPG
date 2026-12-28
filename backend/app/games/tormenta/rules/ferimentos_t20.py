"""Ferimentos, 0 PV, sangramento e morte (Tormenta 20 v1.3, p.236)."""

from __future__ import annotations

import random
from typing import Any, Dict, Mapping, Optional

CD_TESTE_SANGRAMENTO = 15
CD_TESTE_CURA_ESTABILIZAR = 15
CHAVE_FERIMENTOS = "ferimentos_v13"


def limiar_morte_pv(pv_max: int) -> int:
    """Morre ao chegar a −10 ou à metade negativa dos PV máximos (o mais baixo)."""
    metade = max(0, int(pv_max or 0) // 2)
    return min(-10, -metade)


def ferimentos_de_ficha(ficha_json: Optional[Mapping[str, Any]]) -> Dict[str, bool]:
    raw = {}
    if isinstance(ficha_json, Mapping):
        bloco = ficha_json.get(CHAVE_FERIMENTOS)
        if isinstance(bloco, Mapping):
            raw = dict(bloco)
    return {
        "sangrando": bool(raw.get("sangrando")),
        "estavel": bool(raw.get("estavel")),
        "morto": bool(raw.get("morto")),
    }


def gravar_ferimentos_na_ficha(
    ficha_json: Optional[Mapping[str, Any]], ferimentos: Mapping[str, Any]
) -> Dict[str, Any]:
    fj = dict(ficha_json or {})
    fj[CHAVE_FERIMENTOS] = {
        "sangrando": bool(ferimentos.get("sangrando")),
        "estavel": bool(ferimentos.get("estavel")),
        "morto": bool(ferimentos.get("morto")),
    }
    return fj


def estado_vital(
    *,
    pv_atual: int,
    pv_max: int,
    ferimentos: Optional[Mapping[str, Any]] = None,
) -> str:
    fer = ferimentos_de_ficha({CHAVE_FERIMENTOS: dict(ferimentos or {})})
    pv = int(pv_atual)
    if fer["morto"] or pv <= limiar_morte_pv(pv_max):
        return "morto"
    if pv >= 1:
        return "ok"
    if fer["sangrando"]:
        return "sangrando"
    if fer["estavel"]:
        return "estavel"
    return "inconsciente"


def sincronizar_ferimentos_por_pv(
    *,
    pv_antes: int,
    pv_depois: int,
    pv_max: int,
    ferimentos: Optional[Mapping[str, Any]] = None,
) -> Dict[str, bool]:
    """Atualiza flags depois de dano, cura, PATCH de PV ou descanso."""
    atual = ferimentos_de_ficha({CHAVE_FERIMENTOS: dict(ferimentos or {})})
    depois = int(pv_depois)
    antes = int(pv_antes)
    if depois <= limiar_morte_pv(pv_max):
        return {"sangrando": False, "estavel": False, "morto": True}
    if depois >= 1:
        return {"sangrando": False, "estavel": False, "morto": False}

    tomou_dano = depois < antes
    if atual["morto"] and not tomou_dano:
        return {"sangrando": False, "estavel": False, "morto": True}
    if tomou_dano or not atual["estavel"]:
        return {"sangrando": True, "estavel": False, "morto": False}
    return {"sangrando": False, "estavel": True, "morto": False}


def aplicar_dano_letal(
    *,
    pv_atual: int,
    pv_max: int,
    dano: int,
    ferimentos: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    dano_i = max(0, int(dano or 0))
    antes = int(pv_atual)
    depois = antes - dano_i
    fer = sincronizar_ferimentos_por_pv(
        pv_antes=antes,
        pv_depois=depois,
        pv_max=pv_max,
        ferimentos=ferimentos,
    )
    return {
        "pv_antes": antes,
        "pv_depois": depois,
        "dano": dano_i,
        "ferimentos": fer,
        "estado": estado_vital(pv_atual=depois, pv_max=pv_max, ferimentos=fer),
        "limiar_morte": limiar_morte_pv(pv_max),
    }


def aplicar_cura_pv(
    *,
    pv_atual: int,
    pv_max: int,
    cura: int,
    ferimentos: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    cura_i = max(0, int(cura or 0))
    antes = int(pv_atual)
    teto = max(0, int(pv_max or 0))
    depois = min(teto, antes + cura_i)
    fer = sincronizar_ferimentos_por_pv(
        pv_antes=antes,
        pv_depois=depois,
        pv_max=pv_max,
        ferimentos=ferimentos,
    )
    # Cura de pelo menos 1 PV estabiliza quem ainda está em 0 ou menos.
    if cura_i >= 1 and depois <= 0 and not fer["morto"]:
        fer = {"sangrando": False, "estavel": True, "morto": False}
    return {
        "pv_antes": antes,
        "pv_depois": depois,
        "cura": cura_i,
        "ferimentos": fer,
        "estado": estado_vital(pv_atual=depois, pv_max=pv_max, ferimentos=fer),
        "limiar_morte": limiar_morte_pv(pv_max),
    }


def _rolar_d20(seed: Optional[int] = None) -> int:
    rng = random.Random(seed) if seed is not None else random
    return rng.randint(1, 20)


def _rolar_d6(seed: Optional[int] = None) -> int:
    rng = random.Random(seed) if seed is not None else random
    return rng.randint(1, 6)


def teste_sangramento(
    *,
    pv_atual: int,
    pv_max: int,
    bonus_constituicao: int,
    ferimentos: Optional[Mapping[str, Any]] = None,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """No início do turno: Constituição CD 15; falha perde 1d6 PV."""
    fer = ferimentos_de_ficha({CHAVE_FERIMENTOS: dict(ferimentos or {})})
    estado = estado_vital(pv_atual=pv_atual, pv_max=pv_max, ferimentos=fer)
    if estado == "morto":
        raise ValueError("Personagem morto nao faz teste de sangramento.")
    if estado != "sangrando":
        raise ValueError("Personagem nao esta sangrando.")

    d20 = _rolar_d20(seed)
    bonus = int(bonus_constituicao)
    total = d20 + bonus
    sucesso = total >= CD_TESTE_SANGRAMENTO
    dano = 0
    pv_depois = int(pv_atual)
    fer_depois = dict(fer)
    if sucesso:
        fer_depois = {"sangrando": False, "estavel": True, "morto": False}
    else:
        dano = _rolar_d6(None if seed is None else seed + 1)
        aplicado = aplicar_dano_letal(
            pv_atual=pv_atual,
            pv_max=pv_max,
            dano=dano,
            ferimentos=fer,
        )
        pv_depois = int(aplicado["pv_depois"])
        fer_depois = dict(aplicado["ferimentos"])

    return {
        "d20": d20,
        "bonus": bonus,
        "total": total,
        "cd": CD_TESTE_SANGRAMENTO,
        "sucesso": sucesso,
        "dano_sangramento": dano,
        "pv_antes": int(pv_atual),
        "pv_depois": pv_depois,
        "ferimentos": fer_depois,
        "estado": estado_vital(
            pv_atual=pv_depois, pv_max=pv_max, ferimentos=fer_depois
        ),
        "limiar_morte": limiar_morte_pv(pv_max),
    }


def estabilizar_com_cura(
    *,
    pv_atual: int,
    pv_max: int,
    bonus_cura: int,
    ferimentos: Optional[Mapping[str, Any]] = None,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    fer = ferimentos_de_ficha({CHAVE_FERIMENTOS: dict(ferimentos or {})})
    estado = estado_vital(pv_atual=pv_atual, pv_max=pv_max, ferimentos=fer)
    if estado == "morto":
        raise ValueError("Personagem morto nao pode ser estabilizado com Cura.")
    if estado != "sangrando":
        raise ValueError("Personagem nao esta sangrando.")

    d20 = _rolar_d20(seed)
    bonus = int(bonus_cura)
    total = d20 + bonus
    sucesso = total >= CD_TESTE_CURA_ESTABILIZAR
    fer_depois = (
        {"sangrando": False, "estavel": True, "morto": False} if sucesso else dict(fer)
    )
    return {
        "d20": d20,
        "bonus": bonus,
        "total": total,
        "cd": CD_TESTE_CURA_ESTABILIZAR,
        "sucesso": sucesso,
        "pv_atual": int(pv_atual),
        "ferimentos": fer_depois,
        "estado": estado_vital(
            pv_atual=int(pv_atual), pv_max=pv_max, ferimentos=fer_depois
        ),
    }


def aplicar_estado_vital_personagem(ent: Any, *, pv_antes: int) -> Dict[str, bool]:
    """Sincroniza `ficha_json.ferimentos_v13` com o PV atual da entidade."""
    fj = ent.ficha_json if isinstance(getattr(ent, "ficha_json", None), dict) else {}
    fer = sincronizar_ferimentos_por_pv(
        pv_antes=int(pv_antes),
        pv_depois=int(getattr(ent, "pv_atual", 0) or 0),
        pv_max=int(getattr(ent, "pv_max", 0) or 0),
        ferimentos=ferimentos_de_ficha(fj),
    )
    ent.ficha_json = gravar_ferimentos_na_ficha(fj, fer)
    return fer


def bonus_cura_personagem(ent: Any) -> int:
    """Bônus de Cura da ficha (Sab + ½ nível + treino + outros)."""
    from app.games.tormenta.rules.atributos_t20 import contribuicao_atributo_t20
    from app.games.tormenta.rules.pericias_t20 import calcular_bonus_pericia
    from app.games.tormenta.rules.regra_versao_t20 import regra_versao_de_ficha

    fj = ent.ficha_json if isinstance(getattr(ent, "ficha_json", None), dict) else {}
    rv = regra_versao_de_ficha(fj)
    sab = contribuicao_atributo_t20(int(getattr(ent, "sab_valor", 0) or 0), rv)
    treinado = False
    outros = 0
    graduacao = 0
    for row in fj.get("pericias") or []:
        if not isinstance(row, dict):
            continue
        nome = str(row.get("nome") or "").strip().lower()
        if nome != "cura":
            continue
        treinado = bool(row.get("treinado")) or int(row.get("graduacao") or 0) > 0
        try:
            outros = int(row.get("outros") or 0)
        except (TypeError, ValueError):
            outros = 0
        try:
            graduacao = int(row.get("graduacao") or 0)
        except (TypeError, ValueError):
            graduacao = 0
        break
    return calcular_bonus_pericia(
        nivel=int(getattr(ent, "nivel", 1) or 1),
        mod_atributo=sab,
        treinado=treinado,
        graduacao=graduacao,
        outros=outros,
        regra_versao=rv,
    )


def rotulos_condicao_por_estado(estado: str) -> list[str]:
    if estado == "morto":
        return ["Inconsciente"]
    if estado in ("sangrando", "estavel", "inconsciente"):
        rotulos = ["Inconsciente"]
        if estado == "sangrando":
            rotulos.append("Sangrando")
        return rotulos
    return []
