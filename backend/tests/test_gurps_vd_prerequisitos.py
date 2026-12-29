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


def test_deslocamento_ampliado_espaco_aceita_voo():
    erros = validar_pre_requisitos_vd(
        vantagens=[
            {"nome": "Deslocamento Ampliado (Espaço)", "custo": 20},
            {"nome": "Voo", "custo": 40},
        ],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert erros == []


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


def test_hierarquia_religiosa_exige_clericato():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Hierarquia Religiosa", "custo": 5}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Clericato" in e for e in erros)


def test_hierarquia_religiosa_aceita_clericato():
    erros = validar_pre_requisitos_vd(
        vantagens=[
            {"nome": "Hierarquia Religiosa", "custo": 5},
            {"nome": "Clericato", "custo": 5},
        ],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert erros == []


def test_hierarquia_policial_exige_poderes_legais():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Hierarquia Policial", "custo": 5}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Poderes Legais" in e for e in erros)


def test_hierarquia_policial_aceita_poderes_legais():
    erros = validar_pre_requisitos_vd(
        vantagens=[
            {"nome": "Hierarquia Policial", "custo": 5},
            {"nome": "Poderes Legais", "custo": 5},
        ],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert erros == []


def test_regeneracao_exige_ht_10():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Regeneração", "custo": 25}],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=9,
    )
    assert any("HT 10+" in e for e in erros)


def test_regeneracao_incompativel_com_recuperacao_lenta():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Regeneração (Regular)", "custo": 25}],
        desvantagens=[{"nome": "Recuperação Lenta", "custo": -5}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Recuperação Lenta" in e for e in erros)


def test_regeneracao_incompativel_com_sem_recuperacao():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Regeneração (Regular)", "custo": 25}],
        desvantagens=[{"nome": "Sem Recuperação", "custo": -10}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Sem Recuperação" in e for e in erros)


def test_catalogo_recebe_resumo_de_prerequisito():
    catalogo = {
        "vantagens": [{"nome": "Recuperação Acelerada", "custo": 5}],
        "desvantagens": [{"nome": "Atrapalhado", "custo": -5}],
    }
    anexar_prerequisitos_vd_ao_catalogo(catalogo)
    assert catalogo["vantagens"][0]["pre_requisitos_resumo"] == "HT 10+"
    assert (
        "Destreza Manual Elevada"
        in catalogo["desvantagens"][0]["pre_requisitos_resumo"]
    )


def test_visao_hiperespectral_incompativel_com_infravisao():
    erros = validar_pre_requisitos_vd(
        vantagens=[
            {"nome": "Visão Hiperespectral", "custo": 25},
            {"nome": "Infravisão", "custo": 10},
        ],
        desvantagens=[],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Infravisão" in e for e in erros)


def test_fleuma_incompativel_com_fobias():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Fleuma", "custo": 15}],
        desvantagens=[{"nome": "Fobias (Aranhas)", "custo": -10}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Fobia" in e for e in erros)


def test_audicao_agucada_incompativel_com_duro_de_ouvido():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Audição Aguçada", "custo": 2}],
        desvantagens=[{"nome": "Duro de Ouvido", "custo": -10}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Duro de Ouvido" in e for e in erros)


def test_atrapalhado_incompativel_com_destreza_manual():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Destreza Manual Elevada", "custo": 5}],
        desvantagens=[{"nome": "Atrapalhado", "custo": -5}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Destreza Manual Elevada" in e for e in erros)


def test_hemofilia_exige_ht_maximo_10():
    erros = validar_pre_requisitos_vd(
        vantagens=[],
        desvantagens=[{"nome": "Hemofilia", "custo": -30}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=11,
    )
    assert any("HT 10" in e for e in erros)


def test_cegueira_noturna_incompativel_com_visao_noturna():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Visão Noturna", "custo": 1}],
        desvantagens=[{"nome": "Cegueira Noturna", "custo": -10}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Visão Noturna" in e for e in erros)


def test_voz_melodiosa_incompativel_com_voz_irritante():
    erros = validar_pre_requisitos_vd(
        vantagens=[{"nome": "Voz Melodiosa", "custo": 10}],
        desvantagens=[{"nome": "Voz Irritante", "custo": -10}],
        st_valor=10,
        dx_valor=10,
        iq_valor=10,
        ht_valor=10,
    )
    assert any("Voz Irritante" in e for e in erros)
