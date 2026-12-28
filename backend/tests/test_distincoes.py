"""HA-5 — distinções Heróis de Arton."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.games.tormenta.api.v1.regras import router as tormenta_regras_router
from app.games.tormenta.rules.distincoes_t20 import (
    listar_distincoes,
    obter_distincao,
    poderes_de_distincao,
    validar_pre_requisito_distincao,
)
from app.shared.core.deps import get_usuario_atual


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
    assert obter_distincao("cavaleiro_do_corvo")["campo_extra_ficha"] == "nome_anterior"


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
