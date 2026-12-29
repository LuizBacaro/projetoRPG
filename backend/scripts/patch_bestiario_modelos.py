"""Atualiza os 7 modelos do Bestiário 1 com modificadores mecânicos."""

from __future__ import annotations

import json
from pathlib import Path

PATH = (
    Path(__file__).resolve().parents[1]
    / "app"
    / "games"
    / "gurps"
    / "catalogs"
    / "gurps_bestiario1.json"
)

MODELOS = {
    "modelo_morto_vivo": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "humano_padrao",
        "mods": {},
        "rd": 0,
        "vantagens": [
            {"nome": "Fleuma", "custo": 15},
            {"nome": "Não Come nem Bebe", "custo": 10},
            {"nome": "Não Dorme", "custo": 20},
            {"nome": "Não Respira", "custo": 20},
            {"nome": "Hipoalgia", "custo": 10},
            {"nome": "Idade Imutável", "custo": 15},
            {"nome": "Imunidade a Controle Mental", "custo": 30},
            {"nome": "Imunidade a Danos ao Metabolismo", "custo": 30},
            {"nome": "Imunidade a Inconsciência", "custo": 15},
            {"nome": "Indomável", "custo": 15},
            {"nome": "Obstinado", "custo": 5},
            {"nome": "Tolerância a Ferimentos (Sem Sangue, Não-Vivo)", "custo": 25},
            {"nome": "Tolerância à Temperatura 10", "custo": 10},
        ],
        "desvantagens": [
            {"nome": "Aparência (Monstruoso)", "custo": -25},
            {"nome": "Dependência (Mana)", "custo": -50},
            {"nome": "Disosmia", "custo": -5},
            {"nome": "Estigma Social (Morto)", "custo": -20},
            {"nome": "Fragilidade (Não-Natural)", "custo": -50},
            {"nome": "Reprogramável", "custo": -10},
            {"nome": "Riqueza (Falido)", "custo": -25},
            {"nome": "Sem Recuperação (Total)", "custo": -30},
        ],
    },
    "lacedon": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "carnical",
        "mods": {},
        "vantagens": [
            {"nome": "Anfíbio", "custo": 10},
            {"nome": "Membrana Nictitante", "custo": 1},
        ],
        "desvantagens": [],
        "nota": "Modelo sobre carniçal.",
    },
    "livido": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "carnical",
        "mods": {"st": 3, "dx": 1, "iq": 1, "pv": 6, "per": 1},
        "vantagens": [],
        "desvantagens": [{"nome": "Mau Cheiro", "custo": -10}],
    },
    "lich": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "humano_padrao",
        "mods": {"st": -1, "iq": 2, "ht": 2, "vb": 1, "pv": 10, "pf": 3},
        "rd": 5,
        "vantagens": [
            {"nome": "Dentes Afiados", "custo": 1},
            {"nome": "Fleuma", "custo": 15},
            {"nome": "Garras Cegas", "custo": 3},
            {"nome": "Hipoalgia", "custo": 10},
            {"nome": "Idade Imutável", "custo": 15},
            {"nome": "Impossível de Matar 3", "custo": 135},
            {"nome": "Imunidade a Danos ao Metabolismo", "custo": 30},
            {"nome": "Imunidade a Controle Mental", "custo": 30},
            {"nome": "Imunidade a Inconsciência", "custo": 15},
            {"nome": "Indomável", "custo": 15},
            {"nome": "Não Come nem Bebe", "custo": 10},
            {"nome": "Não Dorme", "custo": 20},
            {"nome": "Não Respira", "custo": 20},
            {"nome": "Resistência a Dano 5", "custo": 25},
            {"nome": "Resistência ao Vácuo", "custo": 5},
            {"nome": "Terror", "custo": 40},
            {"nome": "Visão no Escuro", "custo": 25},
        ],
        "desvantagens": [
            {"nome": "Aparência (Monstruoso)", "custo": -25},
            {"nome": "Dependência (Mana)", "custo": -50},
            {"nome": "Disosmia", "custo": -5},
            {"nome": "Estigma Social (Morto)", "custo": -20},
            {"nome": "Fragilidade (Quebradiço)", "custo": -15},
            {"nome": "Magreza", "custo": -5},
            {"nome": "Voz Irritante", "custo": -10},
        ],
        "nota": "Modelo para conjurador.",
    },
    "vampiro": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "humano_padrao",
        "mods": {"st": 6, "dx": 2, "iq": 1, "ht": 2, "vb": 1, "pv": 10, "per": 4},
        "rd": 6,
        "vantagens": [
            {"nome": "Aderência", "custo": 20},
            {"nome": "Controle da Mente", "custo": 40},
            {"nome": "Dominação", "custo": 20},
            {"nome": "Falar com Animais (Lobos e Morcegos)", "custo": 10},
            {"nome": "Formas Alternativas (Morcego, Lobo)", "custo": 30},
            {"nome": "Idade Imutável", "custo": 15},
            {"nome": "Impossível de Matar 2", "custo": 45},
            {"nome": "Imunidade a Danos ao Metabolismo", "custo": 30},
            {"nome": "Insubstancialidade", "custo": 72},
            {"nome": "Mordida de Vampiro", "custo": 40},
            {"nome": "Não Respira", "custo": 20},
            {"nome": "Reflexos em Combate", "custo": 15},
            {"nome": "Regeneração Muito Rápida", "custo": 90},
            {"nome": "Resistência a Dano 6", "custo": 18},
            {"nome": "Silêncio 4", "custo": 20},
            {"nome": "Tolerância a Ferimentos (Não-Vivo)", "custo": 20},
            {"nome": "Visão Noturna 5", "custo": 5},
        ],
        "desvantagens": [
            {"nome": "Apetite Incontrolável (Sangue Humano)", "custo": -15},
            {"nome": "Aversão (Água Corrente)", "custo": -20},
            {"nome": "Aversão (Alho)", "custo": -10},
            {"nome": "Aversão (Símbolos Religiosos)", "custo": -14},
            {"nome": "Dependência (Caixão)", "custo": -40},
            {"nome": "Drenagem (Sangue Humano)", "custo": -10},
            {"nome": "Fraqueza (Luz Solar)", "custo": -60},
            {"nome": "Vulnerabilidade (Prata)", "custo": -20},
        ],
        "nota": "Modelo para personagem.",
    },
    "esqueleto": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "humano_padrao",
        "mods": {"st": -1, "dx": 2, "iq": -2, "vb": 1},
        "rd": 2,
        "vantagens": [
            {"nome": "Garras Cegas", "custo": 3},
            {"nome": "Reflexos em Combate", "custo": 15},
            {"nome": "Resistência a Dano 2", "custo": 10},
            {"nome": "Resistência ao Vácuo", "custo": 5},
        ],
        "desvantagens": [
            {"nome": "Fragilidade (Quebradiço)", "custo": -15},
            {"nome": "Incapaz de Aprender", "custo": -30},
            {"nome": "Magreza", "custo": -5},
            {"nome": "Mudez", "custo": -25},
            {"nome": "Vulnerabilidade (Contusão)", "custo": -30},
        ],
    },
    "zumbi": {
        "importavel": True,
        "modelo": True,
        "base_padrao": "humano_padrao",
        "mods": {"st": 2, "iq": -2, "pv": 4, "deslocamento": -2},
        "rd": 1,
        "vantagens": [
            {"nome": "Garras Cegas", "custo": 3},
            {"nome": "Resistência a Dano 1", "custo": 3},
        ],
        "desvantagens": [
            {"nome": "Incapaz de Aprender", "custo": -30},
            {"nome": "Mau Cheiro", "custo": -10},
            {"nome": "Voz Irritante", "custo": -10},
        ],
    },
}


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    atualizados = 0
    for item in data.get("criaturas") or []:
        slug = str(item.get("slug") or "")
        extra = MODELOS.get(slug)
        if not extra:
            continue
        item.update(extra)
        atualizados += 1
    if atualizados != 7:
        raise SystemExit(f"esperava 7 modelos, atualizei {atualizados}")
    PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"atualizados {atualizados} modelos em {PATH}")


if __name__ == "__main__":
    main()
