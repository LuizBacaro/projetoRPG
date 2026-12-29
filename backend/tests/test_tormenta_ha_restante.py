"""HA-5f, HA-6d/e, HA-7 e HA-8 — catálogos e admissão."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.games.tormenta.api.v1.regras import router as tormenta_regras_router
from app.games.tormenta.rules.catalogo_t20 import filtrar_magias_mb
from app.games.tormenta.rules.dominios_t20 import (
    catalogo_dominios,
    validar_dominio_payload,
)
from app.games.tormenta.rules.herois_arton_catalogos_t20 import (
    catalogo_bases,
    catalogo_capangas,
    catalogo_efeitos_criticos,
    catalogo_itens_inteligentes,
    catalogo_maldicoes,
    catalogo_regras_opcionais,
    catalogo_veiculos,
    consultar_efeito_critico,
    listar_complicacoes,
    normalizar_regras_opcionais_ativas,
    validar_base_ficha,
)
from app.games.tormenta.services.personagem_service import TormentaPersonagemService
from app.shared.core.deps import get_usuario_atual
from app.shared.exceptions.custom_exceptions import DadosInvalidos
from app.shared.models.usuario import PerfilUsuario


@pytest.fixture(scope="function")
def client_regras_tormenta():
    app = FastAPI()
    app.include_router(tormenta_regras_router, prefix="/api/v1")
    u = SimpleNamespace(id=1, perfil="jogador", email="t@example.com", nome="Teste")
    app.dependency_overrides[get_usuario_atual] = lambda: u
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_catalogos_ha_restantes() -> None:
    assert len(catalogo_capangas()["itens"]) == 6
    assert len(catalogo_veiculos()["itens"]) == 5
    comps = listar_complicacoes("bardo")
    assert any(c["slug"] == "amaldicoado" for c in comps["gerais"])
    assert any(c["slug"] == "estrelismo" for c in comps["por_classe"])
    opc = catalogo_regras_opcionais()
    assert any(p["slug"] == "advogado" for p in opc["papeis"])
    assert any(i["slug"] == "anciao" or i["slug"] == "velho" for i in opc["idades"])


def test_api_ha_restante(client_regras_tormenta: TestClient) -> None:
    r = client_regras_tormenta.get("/api/v1/tormenta/regras/capangas")
    assert r.status_code == 200
    assert len(r.json()["itens"]) == 6
    r2 = client_regras_tormenta.get("/api/v1/tormenta/regras/veiculos")
    assert r2.status_code == 200
    assert any(v["slug"] == "dirigivel_goblin" for v in r2.json()["itens"])
    r3 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/complicacoes", params={"classe": "bardo"}
    )
    assert r3.status_code == 200
    r4 = client_regras_tormenta.get("/api/v1/tormenta/regras/regras-opcionais")
    assert r4.status_code == 200
    r4b = client_regras_tormenta.get("/api/v1/tormenta/regras/efeitos-criticos")
    assert r4b.status_code == 200
    r4c = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/efeitos-criticos/consultar",
        params={"tipo_dano": "corte", "localizacao": "cabeca", "severidade": 13},
    )
    assert r4c.status_code == 200
    assert "Morto" in r4c.json()["efeito"]
    r4d = client_regras_tormenta.get("/api/v1/tormenta/regras/bases")
    assert r4d.status_code == 200
    assert any(m["slug"] == "lareira" for m in r4d.json()["mobilias"])
    assert any(p["slug"] == "modesta" for p in r4d.json()["portes"])
    r4g = client_regras_tormenta.get("/api/v1/tormenta/regras/dominios")
    assert r4g.status_code == 200
    assert any(t["slug"] == "floresta" for t in r4g.json()["terrenos"])
    r4e = client_regras_tormenta.get("/api/v1/tormenta/regras/maldicoes")
    assert r4e.status_code == 200
    r4f = client_regras_tormenta.get("/api/v1/tormenta/regras/itens-inteligentes")
    assert r4f.status_code == 200
    r5 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/magias",
        params={"q": "Armadura Elemental", "suplemento": "herois_arton"},
    )
    assert r5.status_code == 200
    assert any(it["slug"] == "armadura_elemental" for it in r5.json()["itens"])
    r6 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/magias", params={"q": "Armadura Elemental"}
    )
    assert r6.status_code == 200
    assert all(it["slug"] != "armadura_elemental" for it in r6.json()["itens"])


def test_magias_ha_so_com_suplemento() -> None:
    rows, _ = filtrar_magias_mb("Armadura Elemental", None, None, None, None, 0, 20)
    assert rows == []
    rows_ha, total = filtrar_magias_mb(
        "Armadura Elemental",
        None,
        None,
        None,
        None,
        0,
        20,
        suplemento="herois_arton",
    )
    assert total >= 1
    assert rows_ha[0]["slug"] == "armadura_elemental"


def test_admissao_distincao_so_mestre() -> None:
    svc = TormentaPersonagemService(None)  # type: ignore[arg-type]
    svc._usuario_pode_mestrar_tormenta = (  # type: ignore[method-assign]
        lambda u: u.perfil in (PerfilUsuario.MESTRE, PerfilUsuario.ADMINISTRADOR)
    )
    jogador = SimpleNamespace(perfil=PerfilUsuario.JOGADOR, id=2)
    mestre = SimpleNamespace(perfil=PerfilUsuario.MESTRE, id=1)
    ficha = {
        "distincao": {"slug": "cavaleiro_do_corvo", "admissao_concluida": True},
    }
    with pytest.raises(DadosInvalidos):
        svc._validar_admissao_distincao(jogador, ficha, {})
    svc._validar_admissao_distincao(mestre, ficha, {})
    svc._validar_admissao_distincao(
        jogador,
        {"distincao": {"slug": "cavaleiro_do_corvo", "admissao_concluida": True}},
        {"distincao": {"slug": "cavaleiro_do_corvo", "admissao_concluida": True}},
    )


def test_lookup_efeito_critico_e_catalogos_ha() -> None:
    efeito = consultar_efeito_critico("fogo", "braco_direito", 4)
    assert efeito["tipo_dano"] == "energia"
    assert efeito["localizacao"] == "braco"
    assert "Vulnerabilidade" in efeito["efeito"]
    assert catalogo_efeitos_criticos()["localizacao_d10"]
    bases = catalogo_bases()
    assert any(c["slug"] == "biblioteca" for c in bases["comodos"])
    assert any(m["slug"] == "gargula_animada" for m in bases["mobilias"])
    assert catalogo_itens_inteligentes()["ego"]["artefato"] == 20
    mald = catalogo_maldicoes()
    assert any(x["slug"] == "temeraria" for x in mald["armas"])
    assert any(x["slug"] == "exaustivo" for x in mald["equipamentos"])
    assert normalizar_regras_opcionais_ativas(["efeitos_criticos", "dominios"]) == [
        "efeitos_criticos",
        "dominios",
    ]
    with pytest.raises(DadosInvalidos):
        normalizar_regras_opcionais_ativas(["modulo_inventado"])


def test_base_um_mobilia_por_comodo() -> None:
    validar_base_ficha(
        {
            "game_suplemento": "herois_arton",
            "base": {
                "nome": "Torre",
                "tipo_slug": "fortificacao",
                "porte_slug": "modesta",
                "seguranca": 5,
                "comodos": [
                    {"slug": "biblioteca", "mobilias": ["prateleiras_reforcadas"]}
                ],
            },
        }
    )
    with pytest.raises(DadosInvalidos):
        validar_base_ficha(
            {
                "game_suplemento": "herois_arton",
                "base": {
                    "tipo_slug": "fortificacao",
                    "porte_slug": "modesta",
                    "comodos": [
                        {
                            "slug": "biblioteca",
                            "mobilias": ["prateleiras_reforcadas", "lareira"],
                        }
                    ],
                },
            }
        )


def test_dominio_catalogo_e_validacao() -> None:
    cat = catalogo_dominios()
    assert any(t["slug"] == "planicie" for t in cat["terrenos"])
    assert any(c["slug"] == "fazenda" for c in cat["construcoes"])
    assert any(a["slug"] == "governar" for a in cat["acoes_turno"])
    assert any(u["slug"] == "milicia" for u in cat["unidades"])
    dados = validar_dominio_payload(
        {
            "nome": "Vale",
            "terreno": "planicie",
            "corte": "inexistente",
            "popularidade": "tolerado",
            "nivel": 1,
            "construcoes": ["fazenda"],
        }
    )
    assert dados["construcoes"] == ["fazenda"]
    with pytest.raises(DadosInvalidos):
        validar_dominio_payload(
            {
                "nome": "Pico",
                "terreno": "montanha",
                "nivel": 5,
            }
        )
