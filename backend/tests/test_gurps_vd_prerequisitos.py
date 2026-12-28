"""Pré-requisitos de vantagens/desvantagens GURPS 4E."""

from app.games.gurps.rules.vd_prerequisitos import (
    anexar_prerequisitos_vd_ao_catalogo,
    validar_pre_requisitos_vd,
)


def test_recuperacao_acelerada_exige_ht_10():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Recuperação Acelerada", "custo": 5}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=9,
    )
    assert any("HT 10+" in e for e in erros)


def test_recuperacao_acelerada_aceita_ht_10():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Recuperação Acelerada", "custo": 5}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert erros == []


def test_titere_exige_possessao_e_aliado():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Títere", "custo": 5}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Possessão" in e for e in erros)
    assert any("Aliados" in e or "Dependentes" in e for e in erros)


def test_titere_aceita_possessao_e_dependente():
    erros = validar_pre_requisitos_vd(
        vantagens=[
            {"nome": "Títere", "custo": 5},
            {"nome": "Possessão", "custo": 100},
        ],
        desvantagens=[{"nome": "Dependentes", "custo": -10}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert erros == []


def test_nocao_tempo_ampliado_incompativel_com_reflexos():
    erros = validar_pre_requisitos_vd(
        vantagens=[
            {"nome": "Noção do Tempo Ampliado", "custo": 45},
            {"nome": "Reflexos em Combate", "custo": 15},
        ],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Reflexos em Combate" in e for e in erros)


def test_deslocamento_ampliado_ar_exige_voo():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Deslocamento Ampliado (Ar)", "custo": 20}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Voo" in e for e in erros)


def test_catalogo_recebe_resumo_de_prerequisito():
    catalogo = {"vantagens": [{"nome": "Recuperação Acelerada", "custo": 5}]}
    anexar_prerequisitos_vd_ao_catalogo(catalogo)
    assert catalogo["vantagens"][0]["pre_requisitos_resumo"] == "HT 10+"
