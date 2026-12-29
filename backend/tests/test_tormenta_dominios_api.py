"""CRUD HTTP de Domínios Tormenta HA-8h."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.games.tormenta.api.v1.dominios import router as tormenta_dominios_router
from app.shared.core.database import Base, get_db
from app.shared.core.deps import get_usuario_atual
from app.shared.core.security import hash_senha
from app.shared.models.usuario import PerfilUsuario, Usuario


@pytest.fixture(scope="function")
def dominio_db():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    import app.models  # noqa: F401

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        jog = Usuario(
            perfil=PerfilUsuario.JOGADOR,
            nome="T20 Jog Dom",
            email="t20dom.jog@example.com",
            senha_hash=hash_senha("SenhaSegura123"),
            ativo=True,
        )
        db.add(jog)
        db.commit()
        db.refresh(jog)
        yield SessionLocal, jog
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def _client(SessionLocal, usuario: Usuario) -> TestClient:
    app = FastAPI()
    app.include_router(tormenta_dominios_router, prefix="/api/v1")

    def _override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_usuario_atual] = lambda: SimpleNamespace(
        id=usuario.id, perfil=usuario.perfil, email=usuario.email, nome=usuario.nome
    )
    return TestClient(app)


def test_criar_listar_e_registrar_turno(dominio_db):
    SessionLocal, jog = dominio_db
    client = _client(SessionLocal, jog)
    criado = client.post(
        "/api/v1/tormenta/dominios",
        json={
            "nome": "Vale das Águias",
            "terreno": "planicie",
            "corte": "inexistente",
            "popularidade": "tolerado",
            "nivel": 1,
            "construcoes": ["fazenda"],
        },
    )
    assert criado.status_code == 201, criado.text
    body = criado.json()
    assert body["nome"] == "Vale das Águias"
    assert body["construcoes"] == ["fazenda"]
    lista = client.get("/api/v1/tormenta/dominios")
    assert lista.status_code == 200
    assert len(lista.json()) == 1
    turno = client.patch(
        f"/api/v1/tormenta/dominios/{body['id']}",
        json={"turno": {"acoes": "governar", "nota": "primeiro turno"}},
    )
    assert turno.status_code == 200, turno.text
    assert turno.json()["turnos"][0]["acoes"] == "governar"


def test_turno_governar_construir_e_recrutar(dominio_db):
    SessionLocal, jog = dominio_db
    client = _client(SessionLocal, jog)
    criado = client.post(
        "/api/v1/tormenta/dominios",
        json={
            "nome": "Vale das Águias",
            "terreno": "planicie",
            "corte": "inexistente",
            "popularidade": "tolerado",
            "nivel": 1,
            "tesouro_lo": 20,
            "construcoes": ["campo_de_treinamento"],
        },
    )
    assert criado.status_code == 201, criado.text
    dominio_id = criado.json()["id"]
    turno = client.patch(
        f"/api/v1/tormenta/dominios/{dominio_id}",
        json={
            "turno": {
                "itens": [
                    {
                        "acao": "construir",
                        "sucesso": True,
                        "construcao": "fazenda",
                    },
                    {
                        "acao": "recrutar_tropas",
                        "sucesso": True,
                        "unidade": "milicia",
                        "quantidade": 1,
                    },
                ]
            }
        },
    )
    assert turno.status_code == 200, turno.text
    body = turno.json()
    assert "fazenda" in body["construcoes"]
    assert body["tropas"]["milicia"] == 1
    assert body["tesouro_lo"] == 17
    governar = client.patch(
        f"/api/v1/tormenta/dominios/{dominio_id}",
        json={"turno": {"itens": [{"acao": "governar", "sucesso": True}]}},
    )
    assert governar.status_code == 200, governar.text
    assert governar.json()["nivel"] == 2
    assert governar.json()["tesouro_lo"] == 7
