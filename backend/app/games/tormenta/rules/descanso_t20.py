"""Recuperação de PV e PM por noite de descanso (Tormenta 20 v1.3, p.106)."""

from __future__ import annotations

from typing import Any, Dict, Optional

QUALIDADES_DESCANSO = ("ruim", "normal", "confortavel", "luxuosa")

_MULTIPLICADOR = {
    "ruim": None,  # metade do nível
    "normal": 1,
    "confortavel": 2,
    "luxuosa": 3,
}


def normalizar_qualidade_descanso(valor: Optional[str]) -> str:
    q = str(valor or "").strip().lower()
    aliases = {
        "ruim": "ruim",
        "má": "ruim",
        "ma": "ruim",
        "normal": "normal",
        "confortavel": "confortavel",
        "confortável": "confortavel",
        "luxuosa": "luxuosa",
        "luxuoso": "luxuosa",
    }
    if q not in aliases:
        raise ValueError(
            "Qualidade de descanso invalida. Use: ruim, normal, confortavel ou luxuosa."
        )
    return aliases[q]


def pontos_recuperados_descanso(nivel: int, qualidade: str) -> int:
    """PV e PM recuperados numa noite (mínimo 8 h). Nunca negativo."""
    nv = max(1, int(nivel or 1))
    q = normalizar_qualidade_descanso(qualidade)
    if q == "ruim":
        return nv // 2
    return nv * int(_MULTIPLICADOR[q] or 1)


def aplicar_recuperacao_descanso(
    *,
    pv_atual: int,
    pv_max: int,
    pa_atual: int,
    pa_max: int,
    nivel: int,
    qualidade: str,
) -> Dict[str, Any]:
    """Aplica recuperação sem ultrapassar o máximo."""
    ganho = pontos_recuperados_descanso(nivel, qualidade)
    pv_antes = int(pv_atual)
    pa_antes = int(pa_atual)
    pv_teto = max(0, int(pv_max))
    pa_teto = max(0, int(pa_max))
    pv_depois = min(pv_teto, pv_antes + ganho)
    pa_depois = min(pa_teto, max(0, pa_antes) + ganho)
    return {
        "qualidade": normalizar_qualidade_descanso(qualidade),
        "nivel": max(1, int(nivel or 1)),
        "recuperacao": ganho,
        "pv_antes": pv_antes,
        "pv_depois": pv_depois,
        "pv_max": pv_teto,
        "pv_recuperados": max(0, pv_depois - pv_antes),
        "pa_antes": pa_antes,
        "pa_depois": pa_depois,
        "pa_max": pa_teto,
        "pa_recuperados": max(0, pa_depois - max(0, pa_antes)),
    }
