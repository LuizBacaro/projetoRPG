#!/usr/bin/env python3
"""Extrai stats do GURPS 4e Bestiário 1 para JSON da Arena.

Só atributos, ataques, RD e remissão de página. Sem prosa do livro.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PDF = ROOT / "livros" / "gurps---gurps-4ed-bestiario-1.pdf"
DEFAULT_JSON = (
    ROOT / "backend" / "app" / "games" / "gurps" / "catalogs" / "gurps_bestiario1.json"
)

IDADES = [
    "Filhote",
    "Muito Jovem",
    "Jovem",
    "Adolescente",
    "Adulto Jovem",
    "Adulto",
    "Experiente",
    "Antigo",
    "Muito Antigo",
    "Venerável",
    "Ancião",
    "Grande Ancião",
]
IDADE_SLUG = {
    "Filhote": "filhote",
    "Muito Jovem": "muito_jovem",
    "Jovem": "jovem",
    "Adolescente": "adolescente",
    "Adulto Jovem": "adulto_jovem",
    "Adulto": "adulto",
    "Experiente": "experiente",
    "Antigo": "antigo",
    "Muito Antigo": "muito_antigo",
    "Venerável": "veneravel",
    "Ancião": "anciao",
    "Grande Ancião": "grande_anciao",
}
DRAGOES = [
    ("Dragão Negro", "dragao_negro", 11),
    ("Dragão Azul", "dragao_azul", 13),
    ("Dragão Verde", "dragao_verde", 15),
    ("Dragão Vermelho", "dragao_vermelho", 17),
    ("Dragão Branco", "dragao_branco", 19),
    ("Dragão de Latão", "dragao_latao", 21),
    ("Dragão de Bronze", "dragao_bronze", 23),
    ("Dragão de Cobre", "dragao_cobre", 25),
    ("Dragão de Ouro", "dragao_ouro", 27),
    ("Dragão de Prata", "dragao_prata", 29),
]


def slugify(nome: str) -> str:
    tabela = str.maketrans(
        "áàâãäéèêëíìîïóòôõöúùûüçÁÀÂÃÄÉÈÊËÍÌÎÏÓÒÔÕÖÚÙÛÜÇ",
        "aaaaaeeeeiiiiooooouuuucAAAAAEEEEIIIIOOOOOUUUUC",
    )
    s = nome.translate(tabela).lower()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s


def num(raw: str) -> float:
    return float(str(raw).replace(",", ".").replace("+", "").strip())


def inteiro(raw: str) -> int:
    return int(round(num(raw)))


def pdf_para_texto(pdf: Path) -> str:
    proc = subprocess.run(
        ["pdftotext", "-layout", str(pdf), "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout


def parse_animais(texto: str) -> list[dict[str, Any]]:
    bloco = texto.split("Animais Atrozes", 1)[1].split("Página 4", 1)[0]
    linhas = [ln.rstrip() for ln in bloco.splitlines()]
    stats: dict[str, dict[str, Any]] = {}
    for ln in linhas:
        m = re.match(
            r"^(Arminho Atroz|Carcaju Atroz|Gorila Atroz|Javali Atroz|Leão Atroz|"
            r"Lobo Atroz|Morcego Atroz|Rato Atroz|Texugo Atroz|Tigre Atroz|"
            r"Tubarão Atroz|Urso Atroz)\s+"
            r"(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+"
            r"([\d,]+)\s+(\d+)\s+(.+?)\s+([+\-]?\d+)\s+(\d+)",
            ln.strip(),
        )
        if not m:
            continue
        nome = m.group(1)
        desl_raw = m.group(12).strip()
        desl_m = re.search(r"(\d+)", desl_raw)
        stats[nome] = {
            "st": int(m.group(2)),
            "dx": int(m.group(3)),
            "iq": int(m.group(4)),
            "ht": int(m.group(5)),
            "pv": int(m.group(6)),
            "vont": int(m.group(7)),
            "per": int(m.group(8)),
            "pf": int(m.group(9)),
            "vb": num(m.group(10)),
            "esquiva": int(m.group(11)),
            "deslocamento": int(desl_m.group(1)) if desl_m else 0,
            "deslocamento_nota": desl_raw,
            "rd": int(m.group(14)),
        }

    ataques: dict[str, list[dict[str, Any]]] = {}
    nh_por_nome: dict[str, int] = {}
    for ln in linhas:
        m = re.match(
            r"^(Arminho Atroz|Carcaju Atroz|Gorila Atroz|Javali Atroz|Leão Atroz|"
            r"Lobo Atroz|Morcego Atroz|Rato Atroz|Texugo Atroz|Tigre Atroz|"
            r"Tubarão Atroz|Urso Atroz)\s+\((\d+)\)\s+(.+)$",
            ln.strip(),
        )
        if not m:
            continue
        nome = m.group(1)
        nh_por_nome[nome] = int(m.group(2))
        partes = [p.strip() for p in m.group(3).split(",") if p.strip()]
        lista = []
        for parte in partes:
            am = re.match(
                r"^([A-Za-zÀ-ÿ' ]+?)\s+(\d+d(?:[+-]\d+)?)\s*(?:\(([^)]+)\))?",
                parte,
            )
            if not am:
                continue
            lista.append(
                {
                    "nome": am.group(1).strip(),
                    "nh": int(m.group(2)),
                    "dano": am.group(2),
                    "tipo_dano": (am.group(3) or "").strip().lower() or None,
                }
            )
        ataques[nome] = lista

    pericias: dict[str, list[dict[str, Any]]] = {}
    for ln in texto.splitlines():
        m = re.match(
            r"^(Arminho Atroz|Carcaju Atroz|Gorila Atroz|Javali Atroz|Leão Atroz|"
            r"Lobo Atroz|Morcego Atroz|Rato Atroz|Texugo Atroz|Tigre Atroz|"
            r"Tubarão Atroz|Urso Atroz):\s*Perícias:\s*(.+)$",
            ln.strip(),
        )
        if not m:
            continue
        itens = []
        for pedaco in m.group(2).rstrip(".").split(","):
            pm = re.match(r"^\s*(.+?)-(\d+)\s*$", pedaco.strip())
            if pm:
                itens.append(
                    {"nome": pm.group(1).strip(), "nh": int(pm.group(2)), "tipo": "—"}
                )
            elif pedaco.strip():
                itens.append({"nome": pedaco.strip(), "nh": 0, "tipo": "—"})
        pericias[m.group(1)] = itens

    saida = []
    for nome, st in stats.items():
        nh = nh_por_nome.get(nome, st["dx"])
        pers = list(pericias.get(nome) or [])
        pers.insert(0, {"nome": "Briga", "nh": nh, "tipo": "DX/M"})
        saida.append(
            {
                "slug": slugify(nome),
                "nome": nome,
                "classe": "Animal",
                "pagina": 4,
                "pontos": None,
                "importavel": True,
                **st,
                "aparar": None,
                "ataques": ataques.get(nome) or [],
                "pericias": pers,
            }
        )
    return saida


def _secao_dragao(texto: str, titulo: str) -> str:
    marcadores = [titulo + ":", "\n" + titulo + "\n", "\n" + titulo + "\r"]
    idx = -1
    for marcador in marcadores:
        idx = texto.find(marcador)
        if idx >= 0:
            break
    if idx < 0:
        idx = texto.rfind(titulo)
    if idx < 0:
        return ""
    resto = texto[idx + len(titulo) :]
    prox = None
    for outro, _, _ in DRAGOES:
        if outro == titulo:
            continue
        for marcador in (outro + ":", "\n" + outro + "\n"):
            j = resto.find(marcador)
            if j > 0 and (prox is None or j < prox):
                prox = j
    fim_mortos = resto.find("Mortos-Vivos")
    cortes = [c for c in (prox, fim_mortos) if c and c > 0]
    return resto[: min(cortes)] if cortes else resto


def parse_dragoes(texto: str) -> list[dict[str, Any]]:
    saida: list[dict[str, Any]] = []
    idade_alt = "|".join(re.escape(i) for i in sorted(IDADES, key=len, reverse=True))
    linha_idade = re.compile(
        rf"^({idade_alt})\s+"
        r"(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+"
        r"([\d,]+)\s+(\d+)\s+(.+?)\s+([+\-]?\d+|—|-)\s+(\d+)(?:/\d+)?"
    )
    linha_ataque = re.compile(
        rf"^({idade_alt})\s+\(\s*(\d+)\)\s+(.+)$"
    )
    for titulo, slug_base, pagina in DRAGOES:
        secao = _secao_dragao(texto, titulo)
        por_idade: dict[str, dict[str, Any]] = {}
        for ln in secao.splitlines():
            m = linha_idade.match(ln.strip())
            if not m:
                continue
            desl_raw = m.group(12).strip()
            desl_m = re.search(r"(\d+)", desl_raw)
            por_idade[m.group(1)] = {
                "st": int(m.group(2)),
                "dx": int(m.group(3)),
                "iq": int(m.group(4)),
                "ht": int(m.group(5)),
                "pv": int(m.group(6)),
                "vont": int(m.group(7)),
                "per": int(m.group(8)),
                "pf": int(m.group(9)),
                "vb": num(m.group(10)),
                "esquiva": int(m.group(11)),
                "deslocamento": int(desl_m.group(1)) if desl_m else 0,
                "deslocamento_nota": desl_raw,
                "rd": int(m.group(14)),
            }
        ataques_idade: dict[str, tuple[int, list[dict[str, Any]]]] = {}
        for ln in secao.splitlines():
            m = linha_ataque.match(ln.strip())
            if not m:
                continue
            nh = int(m.group(2))
            lista = []
            for parte in m.group(3).split(","):
                am = re.search(
                    r"(Mordida|Garra|Claw|Asas|Cauda)\s+(\d+d(?:[+-]\d+)?)",
                    parte,
                    re.I,
                )
                if not am:
                    continue
                nome_atq = am.group(1)
                if nome_atq.lower() == "claw":
                    nome_atq = "Garra"
                lista.append({"nome": nome_atq, "nh": nh, "dano": am.group(2)})
            ataques_idade[m.group(1)] = (nh, lista)
        for idade in IDADES:
            st = por_idade.get(idade)
            if not st:
                continue
            nh, ataques = ataques_idade.get(idade, (st["dx"], []))
            nome = f"{titulo} ({idade})"
            saida.append(
                {
                    "slug": f"{slug_base}_{IDADE_SLUG[idade]}",
                    "nome": nome,
                    "classe": "Dragão",
                    "pagina": pagina,
                    "pontos": None,
                    "importavel": True,
                    **st,
                    "aparar": None,
                    "ataques": ataques,
                    "pericias": [{"nome": "Briga", "nh": nh, "tipo": "DX/M"}],
                }
            )
    return saida


def criaturas_nomeadas() -> list[dict[str, Any]]:
    """Blocos com ficha completa, conferidos no PDF (páginas 5–8 e 32–41)."""
    return [
        {
            "slug": "bulette",
            "nome": "Bulette",
            "classe": "Besta Mágica",
            "pagina": 5,
            "pontos": 240,
            "importavel": True,
            "st": 38,
            "dx": 12,
            "iq": 2,
            "ht": 16,
            "pv": 38,
            "vont": 12,
            "per": 12,
            "pf": 16,
            "vb": 7,
            "deslocamento": 7,
            "esquiva": 11,
            "aparar": None,
            "rd": 12,
            "ataques": [
                {"nome": "Mordida", "nh": 16, "dano": "4d-1", "tipo_dano": "corte"},
                {"nome": "Garra", "nh": 16, "dano": "4d+3", "tipo_dano": "contusao"},
            ],
            "pericias": [
                {"nome": "Briga", "nh": 16, "tipo": "DX/M"},
                {"nome": "Rastreamento", "nh": 14, "tipo": "Per/M"},
                {"nome": "Sobrevivência (Montanhas)", "nh": 14, "tipo": "Per/M"},
            ],
        },
        {
            "slug": "girallon",
            "nome": "Girallon",
            "classe": "Besta Mágica",
            "pagina": 6,
            "pontos": 340,
            "importavel": True,
            "st": 20,
            "dx": 14,
            "iq": 5,
            "ht": 12,
            "pv": 20,
            "vont": 10,
            "per": 14,
            "pf": 12,
            "vb": 7,
            "deslocamento": 8,
            "esquiva": 11,
            "aparar": 12,
            "rd": 4,
            "ataques": [
                {"nome": "Mordida", "nh": 16, "dano": "2d-2", "tipo_dano": "corte"},
                {
                    "nome": "Garra (braços superiores)",
                    "nh": 16,
                    "dano": "2d+2",
                    "tipo_dano": "contusao",
                },
                {
                    "nome": "Garra (braços inferiores)",
                    "nh": 16,
                    "dano": "2d",
                    "tipo_dano": "contusao",
                },
            ],
            "pericias": [
                {"nome": "Briga", "nh": 16, "tipo": "DX/M"},
                {"nome": "Escalada", "nh": 16, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 14, "tipo": "DX/M"},
                {"nome": "Rastreamento", "nh": 9, "tipo": "Per/M"},
            ],
        },
        {
            "slug": "guardiao_protetor",
            "nome": "Guardião Protetor",
            "classe": "Constructo",
            "pagina": 7,
            "pontos": 503,
            "importavel": True,
            "st": 23,
            "dx": 10,
            "iq": 6,
            "ht": 13,
            "pv": 30,
            "vont": 12,
            "per": 10,
            "pf": 0,
            "vb": 5.75,
            "deslocamento": 5,
            "esquiva": 9,
            "aparar": 12,
            "rd": 15,
            "ataques": [
                {"nome": "Soco", "nh": 16, "dano": "2d+2", "tipo_dano": "contusao"},
                {"nome": "Chute", "nh": 14, "dano": "2d+3", "tipo_dano": "contusao"},
            ],
            "pericias": [{"nome": "Briga", "nh": 16, "tipo": "DX/M"}],
        },
        {
            "slug": "krenshar",
            "nome": "Krenshar",
            "classe": "Besta Mágica",
            "pagina": 8,
            "pontos": 49,
            "importavel": True,
            "st": 11,
            "dx": 12,
            "iq": 5,
            "ht": 10,
            "pv": 11,
            "vont": 11,
            "per": 12,
            "pf": 10,
            "vb": 6,
            "deslocamento": 6,
            "esquiva": 10,
            "aparar": None,
            "rd": 3,
            "ataques": [
                {"nome": "Mordida", "nh": 12, "dano": "1d-2", "tipo_dano": "corte"},
                {"nome": "Garra", "nh": 12, "dano": "1d-1", "tipo_dano": "contusao"},
            ],
            "pericias": [
                {"nome": "Briga", "nh": 12, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 13, "tipo": "DX/M"},
                {"nome": "Rastreamento", "nh": 7, "tipo": "Per/M"},
                {"nome": "Salto", "nh": 14, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "bodak",
            "nome": "Bodak",
            "classe": "Morto-vivo",
            "pagina": 32,
            "pontos": 209,
            "importavel": True,
            "st": 13,
            "dx": 12,
            "iq": 6,
            "ht": 10,
            "pv": 25,
            "vont": 11,
            "per": 15,
            "pf": 10,
            "vb": 5.5,
            "deslocamento": 3,
            "esquiva": 9,
            "aparar": 11,
            "rd": 8,
            "ataques": [
                {"nome": "Garra", "nh": 14, "dano": "1d+1", "tipo_dano": "contusao"}
            ],
            "pericias": [
                {"nome": "Briga", "nh": 14, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 12, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "carnical",
            "nome": "Carniçal",
            "classe": "Morto-vivo",
            "pagina": 33,
            "pontos": 214,
            "importavel": True,
            "st": 13,
            "dx": 12,
            "iq": 11,
            "ht": 10,
            "pv": 20,
            "vont": 12,
            "per": 14,
            "pf": 10,
            "vb": 5.5,
            "deslocamento": 5,
            "esquiva": 9,
            "aparar": 11,
            "rd": 2,
            "ataques": [
                {"nome": "Mordida", "nh": 14, "dano": "1d", "tipo_dano": "corte"},
                {"nome": "Garra", "nh": 14, "dano": "1d+1", "tipo_dano": "contusao"},
            ],
            "pericias": [
                {"nome": "Briga", "nh": 14, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 13, "tipo": "DX/M"},
                {"nome": "Salto", "nh": 12, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "cria_vampirica",
            "nome": "Cria Vampírica",
            "classe": "Morto-vivo",
            "pagina": 35,
            "pontos": 380,
            "importavel": True,
            "st": 13,
            "dx": 12,
            "iq": 11,
            "ht": 12,
            "pv": 20,
            "vont": 13,
            "per": 14,
            "pf": 12,
            "vb": 6,
            "deslocamento": 6,
            "esquiva": 10,
            "aparar": 11,
            "rd": 3,
            "ataques": [
                {"nome": "Mordida", "nh": 14, "dano": "1d", "tipo_dano": "corte"},
                {"nome": "Garra", "nh": 14, "dano": "1d+1", "tipo_dano": "contusao"},
            ],
            "pericias": [
                {"nome": "Furtividade", "nh": 14, "tipo": "DX/M"},
                {"nome": "Lábia", "nh": 12, "tipo": "IQ/M"},
                {"nome": "Salto", "nh": 14, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "devorador",
            "nome": "Devorador",
            "classe": "Morto-vivo",
            "pagina": 36,
            "pontos": 751,
            "importavel": True,
            "st": 25,
            "dx": 11,
            "iq": 13,
            "ht": 13,
            "pv": 40,
            "vont": 15,
            "per": 17,
            "pf": 15,
            "vb": 6,
            "deslocamento": 6,
            "esquiva": 10,
            "aparar": 12,
            "rd": 15,
            "ataques": [
                {"nome": "Mordida", "nh": 16, "dano": "2d+3", "tipo_dano": "corte"},
                {"nome": "Garra", "nh": 16, "dano": "2d+5", "tipo_dano": "contusao"},
            ],
            "pericias": [
                {"nome": "Briga", "nh": 16, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 10, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "inumano",
            "nome": "Inumano",
            "classe": "Morto-vivo",
            "pagina": 37,
            "pontos": 233,
            "importavel": True,
            "st": 12,
            "dx": 12,
            "iq": 11,
            "ht": 10,
            "pv": 19,
            "vont": 12,
            "per": 14,
            "pf": 10,
            "vb": 5.5,
            "deslocamento": 5,
            "esquiva": 9,
            "aparar": 11,
            "rd": 4,
            "ataques": [
                {"nome": "Mordida", "nh": 14, "dano": "1d-1", "tipo_dano": "corte"},
                {"nome": "Garra", "nh": 14, "dano": "1d", "tipo_dano": "contusao"},
            ],
            "pericias": [
                {"nome": "Briga", "nh": 14, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 13, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "mumia",
            "nome": "Múmia",
            "classe": "Morto-vivo",
            "pagina": 38,
            "pontos": 361,
            "importavel": True,
            "st": 24,
            "dx": 10,
            "iq": 6,
            "ht": 12,
            "pv": 35,
            "vont": 12,
            "per": 14,
            "pf": 12,
            "vb": 5,
            "deslocamento": 4,
            "esquiva": 9,
            "aparar": 11,
            "rd": 10,
            "ataques": [
                {"nome": "Garra", "nh": 14, "dano": "2d+4", "tipo_dano": "contusao"}
            ],
            "pericias": [
                {"nome": "Briga", "nh": 14, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 12, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "andarilho_noturno",
            "nome": "Andarilho Noturno",
            "classe": "Morto-vivo",
            "pagina": 39,
            "pontos": 1578,
            "importavel": True,
            "st": 50,
            "dx": 13,
            "iq": 16,
            "ht": 15,
            "pv": 83,
            "vont": 18,
            "per": 20,
            "pf": 30,
            "vb": 7,
            "deslocamento": 8,
            "esquiva": 11,
            "aparar": 16,
            "rd": 22,
            "ataques": [
                {"nome": "Garra", "nh": 14, "dano": "5d+11", "tipo_dano": "contusao"}
            ],
            "pericias": [
                {"nome": "Briga", "nh": 25, "tipo": "DX/M"},
                {"nome": "Furtividade", "nh": 16, "tipo": "DX/M"},
            ],
        },
        {
            "slug": "rastejante_noturno",
            "nome": "Rastejante Noturno",
            "classe": "Morto-vivo",
            "pagina": 40,
            "pontos": 1715,
            "importavel": True,
            "st": 160,
            "dx": 12,
            "iq": 16,
            "ht": 15,
            "pv": 200,
            "vont": 18,
            "per": 25,
            "pf": 30,
            "vb": 7,
            "deslocamento": 8,
            "esquiva": 11,
            "aparar": 16,
            "rd": 29,
            "ataques": [
                {"nome": "Mordida", "nh": 24, "dano": "17d+16", "tipo_dano": "corte"},
                {"nome": "Ferrão", "nh": 24, "dano": "17d+34", "tipo_dano": "perfuracao"},
            ],
            "pericias": [{"nome": "Briga", "nh": 24, "tipo": "DX/M"}],
        },
        {
            "slug": "vulto_alado",
            "nome": "Vulto Alado",
            "classe": "Morto-vivo",
            "pagina": 41,
            "pontos": 1432,
            "importavel": True,
            "st": 40,
            "dx": 15,
            "iq": 16,
            "ht": 15,
            "pv": 70,
            "vont": 18,
            "per": 20,
            "pf": 30,
            "vb": 8,
            "deslocamento": 4,
            "esquiva": 11,
            "aparar": 16,
            "rd": 18,
            "ataques": [
                {"nome": "Mordida", "nh": 25, "dano": "4d+4", "tipo_dano": "corte"}
            ],
            "pericias": [
                {"nome": "Briga", "nh": 25, "tipo": "DX/M"},
                {"nome": "Voo", "nh": 17, "tipo": "HT/M"},
            ],
        },
    ]


def modelos() -> list[dict[str, Any]]:
    """Modelos do livro: modificam uma ficha base; não viram combatente sozinhos."""
    return [
        {
            "slug": "modelo_morto_vivo",
            "nome": "Modelo de Morto-Vivo",
            "classe": "Modelo",
            "pagina": 31,
            "pontos": 15,
            "importavel": False,
        },
        {
            "slug": "lacedon",
            "nome": "Lacedon",
            "classe": "Modelo",
            "pagina": 34,
            "pontos": 11,
            "importavel": False,
            "nota": "Modelo sobre carniçal.",
        },
        {
            "slug": "livido",
            "nome": "Lívido",
            "classe": "Modelo",
            "pagina": 34,
            "pontos": 349,
            "importavel": False,
        },
        {
            "slug": "lich",
            "nome": "Lich",
            "classe": "Modelo",
            "pagina": 37,
            "pontos": 613,
            "importavel": False,
            "nota": "Modelo para conjurador.",
        },
        {
            "slug": "vampiro",
            "nome": "Vampiro",
            "classe": "Modelo",
            "pagina": 39,
            "pontos": 614,
            "importavel": False,
            "nota": "Modelo para personagem.",
        },
        {
            "slug": "esqueleto",
            "nome": "Esqueleto",
            "classe": "Modelo",
            "pagina": 42,
            "pontos": -34,
            "importavel": False,
        },
        {
            "slug": "zumbi",
            "nome": "Zumbi",
            "classe": "Modelo",
            "pagina": 43,
            "pontos": -137,
            "importavel": False,
        },
    ]


def montar_catalogo(texto: str) -> dict[str, Any]:
    criaturas = parse_animais(texto) + criaturas_nomeadas() + parse_dragoes(texto)
    criaturas.extend(modelos())
    return {
        "meta": {
            "fonte": "gurps---gurps-4ed-bestiario-1.pdf",
            "titulo": "GURPS 4e Bestiário 1",
            "nota_legal": "Somente stats mecânicos e página; sem prosa do livro.",
            "total": len(criaturas),
        },
        "criaturas": criaturas,
    }


def validar(data: dict[str, Any]) -> None:
    criaturas = data.get("criaturas") or []
    slugs = [c["slug"] for c in criaturas]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("slugs duplicados no bestiário")
    importaveis = [c for c in criaturas if c.get("importavel")]
    if len(importaveis) < 140:
        raise SystemExit(f"poucas criaturas importáveis: {len(importaveis)}")
    for c in importaveis:
        for campo in ("st", "dx", "iq", "ht", "pv", "rd"):
            if c.get(campo) is None:
                raise SystemExit(f"{c['slug']} sem {campo}")
        if not c.get("ataques"):
            raise SystemExit(f"{c['slug']} sem ataques")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    ap.add_argument("--out", type=Path, default=DEFAULT_JSON)
    ap.add_argument("--validate", action="store_true")
    args = ap.parse_args()
    if args.validate:
        data = json.loads(args.out.read_text(encoding="utf-8"))
        validar(data)
        print(f"ok {data['meta']['total']} entradas")
        return 0
    texto = pdf_para_texto(args.pdf)
    data = montar_catalogo(texto)
    validar(data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"escrito {args.out} ({data['meta']['total']} entradas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
