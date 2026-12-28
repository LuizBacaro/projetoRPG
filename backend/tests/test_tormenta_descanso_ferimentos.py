"""Descanso, 0 PV, sangramento e morte — Tormenta 20 v1.3."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.games.tormenta.api.v1.personagens import router as tormenta_personagens_router
from app.games.tormenta.rules.descanso_t20 import (
    aplicar_recuperacao_descanso,
    pontos_recuperados_descanso,
)
from app.games.tormenta.rules.ferimentos_t20 import (
    aplicar_cura_pv,
    aplicar_dano_letal,
    estado_vital,
    limiar_morte_pv,
    sincronizar_ferimentos_por_pv,
)
from app.games.tormenta.rules.ferimentos_t20 import (
    teste_sangramento as rolar_teste_sangramento,
)
from app.shared.core.database import get_db
from app.shared.core.deps import get_usuario_atual


def test_recuperacao_descanso_nivel_7():
    assert pontos_recuperados_descanso(7, "ruim") == 3
    assert pontos_recuperados_descanso(7, "normal") == 7
    assert pontos_recuperados_descanso(7, "confortavel") == 14
    assert pontos_recuperados_descanso(7, "luxuosa") == 21


def test_descanso_nao_ultrapassa_maximo():
    rec = aplicar_recuperacao_descanso(
        pv_atual=18,
        pv_max=20,
        pa_atual=4,
        pa_max=5,
        nivel=7,
        qualidade="normal",
    )
    assert rec["pv_depois"] == 20
    assert rec["pa_depois"] == 5
    assert rec["pv_recuperados"] == 2
    assert rec["pa_recuperados"] == 1


def test_limiar_morte_exemplos_livro():
    assert limiar_morte_pv(12) == -10
    assert limiar_morte_pv(30) == -15


def test_dano_leva_a_zero_fica_sangrando():
    out = aplicar_dano_letal(pv_atual=4, pv_max=12, dano=4)
    assert out["pv_depois"] == 0
    assert out["estado"] == "sangrando"
    assert out["ferimentos"]["sangrando"] is True


def test_dano_alem_do_limiar_mata():
    out = aplicar_dano_letal(pv_atual=2, pv_max=12, dano=12)
    assert out["pv_depois"] == -10
    assert out["estado"] == "morto"


def test_cura_positiva_remove_sangramento():
    fer = {"sangrando": True, "estavel": False, "morto": False}
    out = aplicar_cura_pv(pv_atual=-2, pv_max=12, cura=4, ferimentos=fer)
    assert out["pv_depois"] == 2
    assert out["estado"] == "ok"


def test_sangramento_sucesso_estabiliza():
    fer = {"sangrando": True, "estavel": False, "morto": False}
    # seed 1: primeiro d20 determinístico
    out = rolar_teste_sangramento(
        pv_atual=0,
        pv_max=20,
        bonus_constituicao=20,
        ferimentos=fer,
        seed=1,
    )
    assert out["sucesso"] is True
    assert out["estado"] == "estavel"
    assert out["pv_depois"] == 0


def test_sincroniza_estavel_sem_novo_dano():
    fer = sincronizar_ferimentos_por_pv(
        pv_antes=-1,
        pv_depois=-1,
        pv_max=20,
        ferimentos={"sangrando": False, "estavel": True, "morto": False},
    )
    assert fer["estavel"] is True
    assert estado_vital(pv_atual=-1, pv_max=20, ferimentos=fer) == "estavel"


@pytest.fixture(scope="function")
def tormenta_mesa_db():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    import app.models  # noqa: F401
    from app.shared.core.database import Base
    from app.shared.core.security import hash_senha
    from app.shared.models.usuario import PerfilUsuario
    from app.shared.models.usuario import Usuario as UModel

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        u = UModel(
            perfil=PerfilUsuario.JOGADOR,
            nome="Mesa T20",
            email="mesa.t20@example.com",
            senha_hash=hash_senha("SenhaSegura123"),
            ativo=True,
        )
        db.add(u)
        db.commit()
        db.refresh(u)
        yield SessionLocal, u
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def _client(SessionLocal, usuario) -> TestClient:
    app = FastAPI()
    app.include_router(tormenta_personagens_router, prefix="/api/v1")

    def _db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _db
    app.dependency_overrides[get_usuario_atual] = lambda: SimpleNamespace(
        id=usuario.id,
        email=usuario.email,
        perfil=usuario.perfil,
        nome=usuario.nome,
        ativo=True,
    )
    return TestClient(app)


def test_api_descanso_e_sangramento(tormenta_mesa_db):
    SessionLocal, u = tormenta_mesa_db
    client = _client(SessionLocal, u)
    created = client.post(
        "/api/v1/tormenta/personagens",
        json={
            "tipo": "jogador",
            "nome": "Alvo Mesa",
            "nivel": 7,
            "pv_max": 20,
            "pv_atual": 10,
            "pa_max": 8,
            "pa_atual": 2,
            "for_valor": 8,
            "des_valor": 8,
            "con_valor": 8,
            "int_valor": 18,
            "sab_valor": 8,
            "car_valor": 18,
            "ficha_json": {
                "regra_versao": "mb",
                "atributos_compra": {
                    "for": 8,
                    "des": 8,
                    "con": 8,
                    "int": 18,
                    "sab": 8,
                    "car": 18,
                },
            },
        },
    )
    assert created.status_code == 201, created.text
    pid = created.json()["id"]

    rest = client.post(
        f"/api/v1/tormenta/personagens/{pid}/descanso",
        json={"qualidade": "normal"},
    )
    assert rest.status_code == 200, rest.text
    body = rest.json()
    assert body["pv_recuperados"] == 7
    assert body["personagem"]["pv_atual"] == 17
    assert body["personagem"]["pa_atual"] == 8

    down = client.patch(
        f"/api/v1/tormenta/personagens/{pid}",
        json={"pv_atual": 0},
    )
    assert down.status_code == 200, down.text
    fer = (down.json().get("ficha_json") or {}).get("ferimentos_v13") or {}
    assert fer.get("sangrando") is True

    sang = client.post(
        f"/api/v1/tormenta/personagens/{pid}/ferimentos/sangramento",
        json={"seed": 1},
    )
    assert sang.status_code == 200, sang.text
    assert sang.json()["teste"]["cd"] == 15
