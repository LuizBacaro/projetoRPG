"""Completa o arsenal mecânico de Heróis de Arton (Tabela 3-1 e 3-3)."""

from __future__ import annotations

import json
from pathlib import Path

PATH = (
    Path(__file__).resolve().parents[1]
    / "app"
    / "games"
    / "tormenta"
    / "data"
    / "equipamentos_herois_arton.json"
)

NOVOS = [
    {"slug": "adaga_oposta", "nome": "Adaga oposta", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 12", "dano_p": "1d4", "critico": "19", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "agulha_de_ahlen", "nome": "Agulha de Ahlen", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 10", "dano_p": "1d4", "critico": "19", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "cinquedea", "nome": "Cinquedea", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 18", "dano_p": "1d4", "critico": "19", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "dirk", "nome": "Dirk", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 15", "dano_p": "1d4", "critico": "19", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "espada_larga", "nome": "Espada larga", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 8", "dano_p": "2d4", "critico": "x2", "tipo_dano": "corte", "espacos": 1},
    {"slug": "maca_estrela", "nome": "Maça-estrela", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 20", "dano_p": "2d4", "critico": "x2", "espacos": 1},
    {"slug": "serrilheira", "nome": "Serrilheira", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 25", "dano_p": "1d6", "critico": "19", "tipo_dano": "corte", "espacos": 1},
    {"slug": "desmontador", "nome": "Desmontador", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 20", "espacos": 2},
    {"slug": "espada_de_execucao", "nome": "Espada de execução", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 75", "dano_p": "2d6", "critico": "18/x4", "tipo_dano": "corte", "espacos": 2},
    {"slug": "lanca_de_justa", "nome": "Lança de justa", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 3", "dano_p": "1d8", "critico": "x2", "tipo_dano": "perfuracao", "espacos": 2},
    {"slug": "malho", "nome": "Malho", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 8", "dano_p": "1d10", "critico": "x2", "tipo_dano": "impacto", "espacos": 2},
    {"slug": "martelo_longo", "nome": "Martelo longo", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 12", "dano_p": "2d4", "critico": "x4", "espacos": 2},
    {"slug": "tan_korak", "nome": "Tan-korak", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 40", "dano_p": "1d8", "critico": "x2", "tipo_dano": "impacto", "espacos": 2},
    {"slug": "tai_tai", "nome": "Tai-tai", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 60", "dano_p": "2d4", "critico": "x2", "alcance": "Médio", "tipo_dano": "impacto", "espacos": 2},
    {"slug": "arco_montado", "nome": "Arco montado", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 45", "dano_p": "1d6", "critico": "x3", "alcance": "Médio", "tipo_dano": "perfuracao", "espacos": 2},
    {"slug": "besta_dupla", "nome": "Besta dupla", "categoria": "arma", "secao": "Armas marciais", "custo": "T$ 125", "dano_p": "1d8", "critico": "19", "alcance": "Médio", "tipo_dano": "perfuracao", "espacos": 2},
    {"slug": "kimbata", "nome": "Kimbata", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 12", "dano_p": "1d4", "critico": "18", "tipo_dano": "corte", "espacos": 1},
    {"slug": "clava_grao", "nome": "Clava-grão", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 90", "dano_p": "1d6", "critico": "x2", "tipo_dano": "impacto", "espacos": 1},
    {"slug": "espada_canora", "nome": "Espada canora", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 50", "dano_p": "1d6", "critico": "19", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "espada_gadanho", "nome": "Espada-gadanho", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 40", "dano_p": "1d6", "critico": "18", "tipo_dano": "corte", "espacos": 1},
    {"slug": "lanca_de_falange", "nome": "Lança de falange", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 15", "dano_p": "1d8", "critico": "x3", "alcance": "Curto", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "machado_de_haste", "nome": "Machado de haste", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 40", "dano_p": "1d8", "dano_m": "1d10", "critico": "x3", "tipo_dano": "corte", "espacos": 1},
    {"slug": "rapieira", "nome": "Rapieira", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 50", "dano_p": "1d8", "critico": "18", "tipo_dano": "perfuracao", "espacos": 1},
    {"slug": "marrao", "nome": "Marrão", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 50", "dano_p": "4d4", "critico": "x2", "tipo_dano": "impacto", "espacos": 2},
    {"slug": "montante_cinetico", "nome": "Montante cinético", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 3.000", "dano_p": "2d6", "critico": "19/x4", "tipo_dano": "corte", "espacos": 2},
    {"slug": "boleadeira", "nome": "Boleadeira", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 12", "dano_p": "1d4", "critico": "x2", "alcance": "Curto", "tipo_dano": "impacto", "espacos": 1},
    {"slug": "chakram", "nome": "Chakram", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 15", "dano_p": "1d6", "critico": "x3", "alcance": "Curto", "tipo_dano": "corte", "espacos": 1},
    {"slug": "arco_de_guerra", "nome": "Arco de guerra", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 200", "dano_p": "1d12", "critico": "x3", "alcance": "Médio", "tipo_dano": "perfuracao", "espacos": 2},
    {"slug": "balestra", "nome": "Balestra", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 180", "dano_p": "1d12", "critico": "19", "alcance": "Médio", "tipo_dano": "perfuracao", "espacos": 2},
    {"slug": "besta_de_repeticao", "nome": "Besta de repetição", "categoria": "arma", "secao": "Armas exóticas", "custo": "T$ 250", "dano_p": "1d8", "critico": "19", "alcance": "Médio", "tipo_dano": "perfuracao", "espacos": 2},
    {"slug": "canhao_portatil", "nome": "Canhão portátil", "categoria": "arma", "secao": "Armas de fogo", "custo": "T$ 3.000", "dano_p": "4d10", "critico": "19/x3", "alcance": "Curto", "tipo_dano": "impacto", "espacos": 2},
    {"slug": "sifao_caustico", "nome": "Sifão cáustico", "categoria": "arma", "secao": "Armas de fogo", "custo": "T$ 600", "dano_p": "4d6", "critico": "x2", "alcance": "Especial", "tipo_dano": "acido", "espacos": 2},
    {"slug": "armadura_sensual", "nome": "Armadura sensual", "categoria": "armadura", "custo": "T$ 55", "bonus_ca": 1, "penalidade": 0, "espacos": 2, "tipo": "leve"},
    {"slug": "armadura_engenhoqueiro_goblin", "nome": "Armadura de engenhoqueiro goblin", "categoria": "armadura", "custo": "T$ 85", "bonus_ca": 3, "penalidade": -2, "espacos": 2, "tipo": "leve"},
    {"slug": "cota_de_moedas", "nome": "Cota de moedas", "categoria": "armadura", "custo": "T$ 350", "bonus_ca": 4, "penalidade": -3, "espacos": 2, "tipo": "leve"},
    {"slug": "colete_fora_da_lei", "nome": "Colete fora da lei", "categoria": "armadura", "custo": "T$ 750", "bonus_ca": 5, "penalidade": -5, "espacos": 2, "tipo": "leve"},
    {"slug": "brigantina", "nome": "Brigantina", "categoria": "armadura", "custo": "T$ 75", "bonus_ca": 6, "penalidade": 0, "espacos": 5, "tipo": "pesada"},
    {"slug": "armadura_de_justa", "nome": "Armadura de justa", "categoria": "armadura", "custo": "T$ 1.200", "bonus_ca": 9, "penalidade": -5, "espacos": 5, "tipo": "pesada"},
    {"slug": "armadura_hussardo_alado", "nome": "Armadura de hussardo alado", "categoria": "armadura", "custo": "T$ 4.500", "bonus_ca": 10, "penalidade": -6, "espacos": 5, "tipo": "pesada"},
    {"slug": "escudo_de_vime", "nome": "Escudo de vime", "categoria": "escudo", "custo": "T$ 15", "bonus_ca": 2, "penalidade": -2, "espacos": 2},
    {"slug": "sagna", "nome": "Sagna", "categoria": "escudo", "custo": "T$ 20", "bonus_ca": 2, "penalidade": -3, "espacos": 2},
]


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    itens = data.setdefault("itens", [])
    vistos = {str(i.get("slug") or "") for i in itens if isinstance(i, dict)}
    for item in NOVOS:
        if item["slug"] in vistos:
            continue
        row = dict(item)
        row["fonte_catalogo"] = "herois_arton"
        itens.append(row)
        vistos.add(item["slug"])
    for item in itens:
        if isinstance(item, dict) and item.get("slug") == "armadura_de_pedra":
            item["deslocamento_regra"] = "metade"
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"itens agora: {len(itens)}")


if __name__ == "__main__":
    main()
