"""HA-6: arsenal Heróis de Arton e deslocamento da Armadura de Pedra."""

from app.games.tormenta.rules.catalogo_armaduras_t20 import (
    lista_armaduras_protecao_catalogo,
)
from app.games.tormenta.rules.catalogo_t20 import lista_equipamentos_com_suplemento
from app.games.tormenta.rules.deslocamento_armadura_t20 import deslocamento_com_armadura
from app.games.tormenta.rules.efeitos_ficha_t20 import agregar_efeitos_ficha
from app.games.tormenta.rules.regra_versao_t20 import SUPLEMENTO_HEROIS_ARTON


def test_catalogo_ha_traz_armas_e_escudos_novos():
    nomes = {
        str(item.get("nome") or "")
        for item in lista_equipamentos_com_suplemento(SUPLEMENTO_HEROIS_ARTON)
    }
    assert "Adaga oposta" in nomes
    assert "Escudo de vime" in nomes
    assert "Armadura de pedra" in nomes
    assert "Brigantina" in nomes


def test_catalogo_armaduras_ha_traz_pedra_e_vime():
    nomes = {
        str(item.get("nome") or "")
        for item in lista_armaduras_protecao_catalogo(SUPLEMENTO_HEROIS_ARTON)
    }
    assert "Armadura de pedra" in nomes
    assert "Escudo de vime" in nomes
    assert "Brigantina" in nomes


def test_armadura_de_pedra_divide_deslocamento():
    assert (
        deslocamento_com_armadura(9, [{"nome": "Armadura de pedra", "tipo": "pesada"}])
        == 4
    )


def test_armadura_pesada_reduz_tres_metros():
    assert deslocamento_com_armadura(9, [{"nome": "Brunea", "tipo": "pesada"}]) == 6


def test_agregar_efeitos_aplica_metade_na_armadura_de_pedra():
    agg = agregar_efeitos_ficha(
        {
            "deslocamento": "9 m",
            "armaduras_protecao": [{"nome": "Armadura de pedra", "tipo": "pesada"}],
        }
    )
    assert agg["totais"]["deslocamento_m"] == 4


def test_anao_nao_reduz_deslocamento_por_armadura():
    agg = agregar_efeitos_ficha(
        {
            "deslocamento": "6",
            "desloc_nao_reduz_armadura_carga": True,
            "armaduras_protecao": [{"nome": "Brunea", "tipo": "pesada"}],
        }
    )
    assert agg["totais"]["deslocamento_m"] == 6
