"""Grimório e conjuração GURPS 4E."""

from __future__ import annotations

from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.games.gurps.api.v1.combate import router as gurps_combate_router
from app.games.gurps.api.v1.personagens import router as gurps_personagens_router
from app.games.gurps.catalogs.magias_catalog import listar_magias
from app.games.gurps.models.campanha import GurpsCampanha
from app.games.gurps.rules.magia import (
    custo_apos_resultado,
    custo_energia_efetivo,
    validar_pre_requisitos_magias,
)
from app.shared.core.database import get_db
from app.shared.core.deps import get_usuario_atual
from app.shared.models.usuario import Usuario


def _usuario(u: Usuario) -> SimpleNamespace:
    return SimpleNamespace(id=u.id, perfil=u.perfil, email=u.email, nome=u.nome)


def _build_client(SessionLocal, usuario: SimpleNamespace) -> TestClient:
    app = FastAPI()
    app.include_router(gurps_personagens_router, prefix="/api/v1")
    app.include_router(gurps_combate_router, prefix="/api/v1")

    def _override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_usuario_atual] = lambda: usuario
    return TestClient(app)


def test_catalogo_grimorio_tem_lista_mecanica():
    itens = listar_magias()
    assert len(itens) == 93
    nomes = {i["nome"] for i in itens}
    assert "Localizar Água" in nomes
    assert "Bola de Fogo" in nomes
    assert all("descricao" not in i for i in itens)
    localizar = next(i for i in itens if i["nome"] == "Localizar Água")
    assert localizar["custo_pf"] == 2
    assert localizar["classe"] == "Informação"


def test_sem_aptidao_magica_nao_aprende_magia():
    erros = validar_pre_requisitos_magias(
        magias=[{"nome": "Localizar Água", "nh": 12, "custo": 2}],
        vantagens=[],
        iq=12,
    )
    assert any("Aptidão Mágica" in e for e in erros)


def test_purificar_agua_exige_localizar_agua():
    erros = validar_pre_requisitos_magias(
        magias=[{"nome": "Purificar a Água", "nh": 12, "custo": 1}],
        vantagens=[{"nome": "Aptidão Mágica", "custo": 5}],
        iq=12,
    )
    assert any("Localizar Água" in e for e in erros)


def test_grimorio_basico_com_magery_0_passa():
    erros = validar_pre_requisitos_magias(
        magias=[
            {"nome": "Localizar Água", "nh": 12, "custo": 2},
            {"nome": "Purificar a Água", "nh": 12, "custo": 1},
        ],
        vantagens=[{"nome": "Aptidão Mágica", "custo": 5}],
        iq=12,
    )
    assert erros == []


def test_custo_reduz_com_nh_alto():
    assert custo_energia_efetivo(3, 14) == 3
    assert custo_energia_efetivo(3, 15) == 2
    assert custo_energia_efetivo(3, 20) == 1


def test_fracasso_gasta_1_pf_e_informacao_gasta_tudo():
    assert (
        custo_apos_resultado(
            custo_efetivo=4,
            sucesso=False,
            sucesso_decisivo=False,
            falha_critica=False,
            informacao=False,
            mana_nivel="normal",
        )
        == 1
    )
    assert (
        custo_apos_resultado(
            custo_efetivo=4,
            sucesso=False,
            sucesso_decisivo=False,
            falha_critica=False,
            informacao=True,
            mana_nivel="normal",
        )
        == 4
    )


def test_api_catalogo_magias_e_rejeita_ficha_sem_magery(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/magias")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["meta"]["total"] == 93
    assert len(body["itens"]) == 93

    r2 = client.post(
        "/api/v1/gurps/personagens",
        json={
            "nome": "Sem magery",
            "tipo": "jogador",
            "extras": {"magias": [{"nome": "Luz", "nh": 12, "custo": 1}]},
        },
    )
    assert r2.status_code in (400, 422), r2.text
    assert "aptidão mágica" in str(r2.json().get("detail", "")).lower()


def test_conjurar_sucesso_gasta_pf_e_usa_concentrar(
    gurps_personagens_com_campanha_db,
):
    SessionLocal, u1, _ = gurps_personagens_com_campanha_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json={
            "nome": "Mago",
            "tipo": "jogador",
            "fadiga_valor": 10,
            "fadiga_atual": 10,
            "vantagens": [{"nome": "Aptidão Mágica", "custo": 5}],
            "extras": {"magias": [{"nome": "Luz", "nh": 14, "custo": 1}]},
        },
    )
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    outro = client.post(
        "/api/v1/gurps/personagens",
        json={"nome": "Alvo", "tipo": "jogador", "velocidade_valor": 4.0},
    )
    assert outro.status_code == 201, outro.text

    ini = client.post(
        "/api/v1/gurps/combate/iniciar",
        json={"personagem_ids": [pid, outro.json()["id"]]},
    )
    assert ini.status_code == 200, ini.text
    if ini.json()["personagem_ativo_id"] != pid:
        client.post("/api/v1/gurps/combate/avancar-turno")

    conj = client.post(
        "/api/v1/gurps/combate/conjurar",
        json={"nome_magia": "Luz", "dados": [1, 2, 3]},
    )
    assert conj.status_code == 200, conj.text
    body = conj.json()
    assert body["manobra"] == "concentrar"
    assert body["teste"]["sucesso"] is True
    assert body["pf_gastos"] == 1
    assert body["fadiga_depois"] == 9

    st = client.get("/api/v1/gurps/combate/status")
    assert st.json()["manobra_ativa"] == "concentrar"


def test_conjurar_mana_nula_bloqueia(gurps_personagens_com_campanha_db):
    SessionLocal, u1, _ = gurps_personagens_com_campanha_db
    db = SessionLocal()
    try:
        camp = db.query(GurpsCampanha).first()
        camp.mana_nivel = "nenhum"
        db.commit()
        campanha_id = camp.id
    finally:
        db.close()

    client = _build_client(SessionLocal, _usuario(u1))
    r = client.post(
        "/api/v1/gurps/personagens",
        json={
            "nome": "Mago sem mana",
            "tipo": "jogador",
            "campanha_id": campanha_id,
            "vantagens": [{"nome": "Aptidão Mágica 1", "custo": 15}],
            "extras": {"magias": [{"nome": "Luz", "nh": 14, "custo": 1}]},
        },
    )
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    ini = client.post("/api/v1/gurps/combate/iniciar", json={"personagem_ids": [pid]})
    assert ini.status_code == 200, ini.text
    conj = client.post(
        "/api/v1/gurps/combate/conjurar",
        json={"nome_magia": "Luz", "dados": [1, 2, 3]},
    )
    assert conj.status_code == 422, conj.text
    assert "mana" in str(conj.json().get("detail", "")).lower()
