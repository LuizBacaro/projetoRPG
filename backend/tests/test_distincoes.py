"""HA-5 — distinções Heróis de Arton."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.games.tormenta.api.v1.regras import router as tormenta_regras_router
from app.games.tormenta.rules.catalogo_t20 import filtrar_talentos_mb
from app.games.tormenta.rules.distincoes_t20 import (
    listar_distincoes,
    listar_poderes_distincao_catalogo,
    obter_distincao,
    poderes_de_distincao,
    poderes_distincao_disponiveis_ficha,
    validar_pre_requisito_distincao,
    validar_vinculo_poder_distincao,
)
from app.games.tormenta.rules.poderes_herois_arton_t20 import poderes_disponiveis_ficha
from app.games.tormenta.services.personagem_talentos_service import (
    TormentaPersonagemTalentosService,
)
from app.shared.core.deps import get_usuario_atual
from app.shared.exceptions.custom_exceptions import DadosInvalidos


@pytest.fixture(scope="function")
def client_regras_tormenta():
    app = FastAPI()
    app.include_router(tormenta_regras_router, prefix="/api/v1")
    u = SimpleNamespace(id=1, perfil="jogador", email="t@example.com", nome="Teste")
    app.dependency_overrides[get_usuario_atual] = lambda: u
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_catalogo_tem_36_distincoes() -> None:
    rows = listar_distincoes()
    assert len(rows) == 36
    slugs = {r["slug"] for r in rows}
    assert "aeronauta_goblin" in slugs
    assert "cavaleiro_do_corvo" in slugs


def test_filtro_raca_goblin_inclui_aeronauta() -> None:
    rows = listar_distincoes(pre_requisito_raca="goblin")
    slugs = {r["slug"] for r in rows}
    assert "aeronauta_goblin" in slugs
    assert "engenhoqueiro_goblin" in slugs
    assert "amazona" in slugs


def test_validar_aeronauta_goblin_recusa_humano() -> None:
    err = validar_pre_requisito_distincao(
        "aeronauta_goblin", {"raca_tormenta_slug": "humano"}
    )
    assert err is not None
    ok = validar_pre_requisito_distincao(
        "aeronauta_goblin", {"raca_tormenta_slug": "goblin"}
    )
    assert ok is None


def test_poderes_cavaleiro_do_corvo() -> None:
    poderes = poderes_de_distincao("cavaleiro_do_corvo")
    slugs = {p["slug"] for p in poderes}
    assert "lingua_dos_corvos" in slugs
    assert "nao_tenho_nome" in slugs
    assert "reconhecimento_e_infiltracao" in slugs
    assert obter_distincao("cavaleiro_do_corvo")["campo_extra_ficha"] == "nome_anterior"


def test_todas_distincoes_tem_arvore_de_poderes() -> None:
    for dist in listar_distincoes():
        poderes = poderes_de_distincao(dist["slug"])
        assert poderes, dist["slug"]
        assert any(p["slug"] for p in poderes)


def test_api_distincoes(client_regras_tormenta: TestClient) -> None:
    r = client_regras_tormenta.get("/api/v1/tormenta/regras/distincoes")
    assert r.status_code == 200
    data = r.json()
    assert len(data["distincoes"]) == 36
    r2 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/distincoes/aeronauta_goblin/poderes"
    )
    assert r2.status_code == 200
    r3 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/distincoes",
        params={"pre_requisito_raca": "goblin"},
    )
    assert r3.status_code == 200
    slugs = {d["slug"] for d in r3.json()["distincoes"]}
    assert "aeronauta_goblin" in slugs
    r4 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/distincoes/nao_existe/poderes"
    )
    assert r4.status_code == 404


def _ficha_corvo(*, admissao: bool) -> dict:
    return {
        "game_suplemento": "herois_arton",
        "regra_versao": "v13",
        "raca_tormenta_slug": "humano",
        "distincao": {
            "slug": "cavaleiro_do_corvo",
            "admissao_concluida": admissao,
            "poderes_adquiridos": [],
        },
    }


def test_catalogo_poderes_distincao_inclui_arvores() -> None:
    rows = listar_poderes_distincao_catalogo()
    slugs = {r["slug"] for r in rows}
    assert "lingua_dos_corvos" in slugs
    assert "assassinato_silencioso" in slugs
    assert "combate_aereo" in slugs
    assert len(rows) >= 36


def test_poderes_distincao_disponiveis_exigem_admissao() -> None:
    assert poderes_distincao_disponiveis_ficha(_ficha_corvo(admissao=False)) == []
    slugs = {
        r["slug"]
        for r in poderes_distincao_disponiveis_ficha(_ficha_corvo(admissao=True))
    }
    assert "lingua_dos_corvos" in slugs
    ha = {r["slug"] for r in poderes_disponiveis_ficha(_ficha_corvo(admissao=True))}
    assert "lingua_dos_corvos" in ha
    assert "assassinato_silencioso" in ha


def test_filtrar_classe_inclui_poder_distincao() -> None:
    rows, total = filtrar_talentos_mb(
        "corvos",
        0,
        20,
        categoria_v13="classe",
        suplemento="herois_arton",
        distincao="cavaleiro_do_corvo",
    )
    slugs = {r.get("slug") for r in rows}
    assert "lingua_dos_corvos" in slugs
    assert total >= 1
    rows_classe, total_classe = filtrar_talentos_mb(
        None,
        0,
        200,
        categoria_v13="classe",
        suplemento="herois_arton",
        distincao="cavaleiro_do_corvo",
    )
    cats = {str(r.get("categoria_v13")) for r in rows_classe}
    assert "classe" in cats
    assert total_classe >= 2


def test_api_poderes_categoria_distincao(client_regras_tormenta: TestClient) -> None:
    r = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/poderes",
        params={
            "suplemento": "herois_arton",
            "categoria_v13": "distincao",
            "distincao": "cavaleiro_do_corvo",
            "limit": 20,
        },
    )
    assert r.status_code == 200, r.text
    itens = r.json()["itens"]
    slugs = {it.get("slug") for it in itens}
    assert "lingua_dos_corvos" in slugs
    assert "assassinato_silencioso" in slugs
    assert all(it.get("distincao_slug") == "cavaleiro_do_corvo" for it in itens)
    r2 = client_regras_tormenta.get(
        "/api/v1/tormenta/regras/poderes",
        params={"categoria_v13": "distincao", "limit": 20},
    )
    assert r2.status_code == 200
    assert r2.json()["total"] == 0


def test_validar_vinculo_poder_distincao_exige_admissao() -> None:
    with pytest.raises(DadosInvalidos):
        validar_vinculo_poder_distincao(
            "Língua dos Corvos", _ficha_corvo(admissao=False)
        )
    validar_vinculo_poder_distincao("Língua dos Corvos", _ficha_corvo(admissao=True))
    validar_vinculo_poder_distincao("Ataque Poderoso", _ficha_corvo(admissao=False))


def test_preview_recusa_poder_distincao_sem_admissao() -> None:
    res = TormentaPersonagemTalentosService.preview_validar_pre_requisitos(
        {
            "nome_poder": "Assassinato Silencioso",
            "regra_versao": "v13",
            "nivel": 1,
            "ficha_json": _ficha_corvo(admissao=False),
        }
    )
    assert res["valido"] is False
    assert "admissão" in (res.get("motivo") or "").lower()
