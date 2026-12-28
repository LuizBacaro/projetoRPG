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
