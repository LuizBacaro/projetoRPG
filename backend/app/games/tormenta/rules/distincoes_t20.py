"""Distinções do suplemento Heróis de Arton v1.1 (HA-5)."""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

_DATA_JSON = (
    Path(__file__).resolve().parent.parent / "data" / "distincoes_herois_arton.json"
)


def _slugify(texto: str) -> str:
    s = unicodedata.normalize("NFKD", str(texto or ""))
    s = s.encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


@lru_cache(maxsize=1)
def _documento() -> Dict[str, Any]:
    if not _DATA_JSON.is_file():
        return {"distincoes": []}
    return json.loads(_DATA_JSON.read_text(encoding="utf-8"))


def _normalizar_item(row: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    slug = _slugify(str(row.get("slug") or row.get("nome") or ""))
    if not slug:
        return None
    pre = (
        row.get("pre_requisitos") if isinstance(row.get("pre_requisitos"), dict) else {}
    )
    poderes_raw = row.get("poderes") if isinstance(row.get("poderes"), list) else []
    poderes: List[Dict[str, Any]] = []
    for p in poderes_raw:
        if not isinstance(p, dict):
            continue
        ps = _slugify(str(p.get("slug") or p.get("nome") or ""))
        if not ps:
            continue
        poderes.append(
            {
                "slug": ps,
                "nome": str(p.get("nome") or ps).strip(),
                "pm": int(p.get("pm") or 0),
            }
        )
    item: Dict[str, Any] = {
        "slug": slug,
        "nome": str(row.get("nome") or slug).strip(),
        "pagina": row.get("pagina"),
        "fonte_catalogo": str(row.get("fonte_catalogo") or "herois_arton"),
        "admissao_resumo": str(row.get("admissao_resumo") or "").strip(),
        "pre_requisitos": {
            k: str(v).strip().lower() for k, v in pre.items() if str(v).strip()
        },
        "poderes": poderes,
    }
    extra = str(row.get("campo_extra_ficha") or "").strip()
    if extra:
        item["campo_extra_ficha"] = extra
    return item


def listar_distincoes(
    pre_requisito_raca: Optional[str] = None,
) -> List[Dict[str, Any]]:
    rows = _documento().get("distincoes") or []
    out: List[Dict[str, Any]] = []
    raca = _slugify(pre_requisito_raca or "")
    for row in rows:
        if not isinstance(row, dict):
            continue
        item = _normalizar_item(row)
        if not item:
            continue
        exigida = str((item.get("pre_requisitos") or {}).get("raca") or "")
        if raca and exigida and exigida != raca:
            continue
        out.append(item)
    return out


def obter_distincao(slug: str) -> Optional[Dict[str, Any]]:
    alvo = _slugify(slug)
    for item in listar_distincoes():
        if item["slug"] == alvo:
            return item
    return None


def poderes_de_distincao(slug: str) -> List[Dict[str, Any]]:
    item = obter_distincao(slug)
    if not item:
        return []
    return list(item.get("poderes") or [])


def listar_poderes_distincao_catalogo() -> List[Dict[str, Any]]:
    """Poderes nomeados das distinções, no formato do catálogo de poderes."""
    out: List[Dict[str, Any]] = []
    for dist in listar_distincoes():
        pagina = dist.get("pagina")
        pagina_ref = f"HA p.{pagina}" if pagina else None
        for poder in dist.get("poderes") or []:
            slug = str(poder.get("slug") or "").strip()
            nome = str(poder.get("nome") or slug).strip()
            if not slug or not nome:
                continue
            item: Dict[str, Any] = {
                "slug": slug,
                "nome": nome,
                "fonte_catalogo": "herois_arton",
                "categoria_v13": "distincao",
                "secao": f"Distinção · {dist['nome']}",
                "categoria": "Distinção",
                "distincao_slug": dist["slug"],
                "custo_pm": int(poder.get("pm") or 0),
                "prerequisitos": (f"Distinção {dist['nome']}; admissão concluída"),
            }
            if pagina_ref:
                item["pagina_referencia"] = pagina_ref
            out.append(item)
    return out


def poder_distincao_por_nome(nome: str) -> Optional[Dict[str, Any]]:
    n = str(nome or "").strip().lower()
    if len(n) < 2:
        return None
    slug = _slugify(nome)
    for row in listar_poderes_distincao_catalogo():
        if str(row.get("nome") or "").strip().lower() == n:
            return dict(row)
        if row.get("slug") == slug:
            return dict(row)
    return None


def _distincao_ficha(ficha_json: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    fj = ficha_json or {}
    raw = fj.get("distincao")
    return dict(raw) if isinstance(raw, dict) else {}


def poderes_distincao_disponiveis_ficha(
    ficha_json: Optional[Mapping[str, Any]],
) -> List[Dict[str, Any]]:
    """Poderes da distinção da ficha quando a admissão está concluída."""
    from app.games.tormenta.rules.regra_versao_t20 import (
        SUPLEMENTO_HEROIS_ARTON,
        game_suplemento_de_ficha,
    )

    if game_suplemento_de_ficha(ficha_json) != SUPLEMENTO_HEROIS_ARTON:
        return []
    dist = _distincao_ficha(ficha_json)
    slug = _slugify(str(dist.get("slug") or ""))
    if not slug or not bool(dist.get("admissao_concluida")):
        return []
    return [
        dict(row)
        for row in listar_poderes_distincao_catalogo()
        if row.get("distincao_slug") == slug
    ]


def validar_vinculo_poder_distincao(
    nome: str, ficha_json: Optional[Mapping[str, Any]]
) -> None:
    """
    Exige suplemento HA, distinção correspondente e admissão concluída.
    No-op se ``nome`` não for um poder de distinção catalogado.
    """
    from app.games.tormenta.rules.regra_versao_t20 import (
        SUPLEMENTO_HEROIS_ARTON,
        game_suplemento_de_ficha,
    )
    from app.shared.exceptions.custom_exceptions import DadosInvalidos

    row = poder_distincao_por_nome(nome)
    if not row:
        return
    nom = str(row.get("nome") or nome).strip()
    if game_suplemento_de_ficha(ficha_json) != SUPLEMENTO_HEROIS_ARTON:
        raise DadosInvalidos(
            f"«{nom}» é um poder de Distinção (Heróis de Arton). "
            "Ative o suplemento na ficha."
        )
    dist = _distincao_ficha(ficha_json)
    slug_ficha = _slugify(str(dist.get("slug") or ""))
    slug_poder = str(row.get("distincao_slug") or "")
    if not slug_ficha or slug_ficha != slug_poder:
        raise DadosInvalidos(
            f"«{nom}» pertence a outra distinção. "
            "Selecione a distinção correspondente na ficha."
        )
    if not bool(dist.get("admissao_concluida")):
        raise DadosInvalidos(f"«{nom}» exige admissão concluída na distinção.")


def _raca_ficha(ficha_json: Optional[Mapping[str, Any]]) -> str:
    fj = ficha_json or {}
    for key in ("raca_tormenta_slug", "raca_slug", "raca"):
        val = _slugify(str(fj.get(key) or ""))
        if val:
            return val
    return ""


def _tamanho_ficha(ficha_json: Optional[Mapping[str, Any]]) -> str:
    fj = ficha_json or {}
    return _slugify(str(fj.get("tamanho") or fj.get("tamanho_racial_ui") or ""))


def validar_pre_requisito_distincao(
    slug: str, ficha_json: Optional[Mapping[str, Any]]
) -> Optional[str]:
    """Devolve mensagem de erro ou None se o pré-requisito mecânico passa."""
    item = obter_distincao(slug)
    if not item:
        return "Distinção não encontrada."
    pre = item.get("pre_requisitos") or {}
    raca_exigida = str(pre.get("raca") or "")
    if raca_exigida:
        raca = _raca_ficha(ficha_json)
        if raca != raca_exigida:
            return f"Esta distinção exige raça {raca_exigida}."
    tam_exigido = str(pre.get("tamanho") or "")
    if tam_exigido:
        tam = _tamanho_ficha(ficha_json)
        if tam and tam != tam_exigido:
            return f"Esta distinção exige tamanho {tam_exigido}."
    return None
