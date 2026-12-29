"""Integração HTTP — personagens GURPS (extras, validação, RBAC básico)."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.dependencies import get_file_service
from app.games.gurps.api.v1.personagens import router as gurps_personagens_router
from app.games.gurps.catalogs.lite_catalog import montar_catalogo_de_arquivos
from app.games.gurps.repositories.catalogo_ficha_repository import (
    repopular_catalogo_ficha_de_arquivos,
)
from app.games.gurps.schemas.personagem import GURPS_EXTRAS_MAX_JSON_BYTES
from app.services.file_service import FileService
from app.shared.core.database import get_db
from app.shared.core.deps import get_usuario_atual
from app.shared.models.usuario import Usuario


def _build_client(SessionLocal, usuario: SimpleNamespace) -> TestClient:
    app = FastAPI()
    app.include_router(gurps_personagens_router, prefix="/api/v1")

    def _override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_usuario_atual] = lambda: usuario
    return TestClient(app)


def _usuario(u: Usuario) -> SimpleNamespace:
    return SimpleNamespace(id=u.id, perfil=u.perfil, email=u.email, nome=u.nome)


def _payload_criar(**overrides):
    body = {
        "nome": "Personagem Teste",
        "tipo": "jogador",
        "extras": {
            "criacao": "2026-05-01",
            "equipamento": "Ração",
            "hit": {"cranio": "3"},
            "enc": {"leve": {"fp": "1", "d": "0"}},
            "arma": {"golp": "sw", "bal": "thr", "nh": "12"},
        },
    }
    body.update(overrides)
    return body


def test_criar_personagem_persiste_extras_e_versao_v(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post("/api/v1/gurps/personagens", json=_payload_criar())
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["id"] >= 1
    assert data["dono_id"] == u1.id
    ex = data["extras"]
    assert ex.get("v") == 1
    assert ex["hit"]["cranio"] == "3"
    assert ex["equipamento"] == "Ração"

    r2 = client.get(f"/api/v1/gurps/personagens/{data['id']}")
    assert r2.status_code == 200
    assert r2.json()["extras"]["hit"]["cranio"] == "3"


def test_patch_nome_nao_apaga_extras(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    c = client.post("/api/v1/gurps/personagens", json=_payload_criar(nome="Alpha"))
    pid = c.json()["id"]

    r = client.patch(f"/api/v1/gurps/personagens/{pid}", json={"nome": "Beta"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["nome"] == "Beta"
    assert body["extras"]["hit"]["cranio"] == "3"
    assert body["extras"].get("v") == 1


def test_criar_personagem_persiste_lista_de_armas(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            extras={
                "v": 1,
                "armas": [
                    {
                        "slug": "espada_larga",
                        "nome": "Espada Larga",
                        "golp": "sw+1",
                        "nh": "14",
                        "em_uso": True,
                    },
                    {
                        "slug": "arco_longo",
                        "nome": "Arco Longo",
                        "golp": "gdp+2",
                        "prec": "3",
                        "em_uso": False,
                    },
                ],
                "arma": {"golp": "sw+1", "nh": "14"},
            }
        ),
    )
    assert r.status_code == 201, r.text
    extras = r.json()["extras"]
    assert len(extras["armas"]) == 2
    assert extras["armas"][0]["slug"] == "espada_larga"
    assert extras["arma"]["golp"] == "sw+1"


def test_criar_personagem_persiste_item_customizado(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            extras={
                "v": 1,
                "armaduras": [
                    {
                        "slug": "custom_corselete_mesa",
                        "nome": "Corselete da mesa",
                        "rd": 3,
                        "peso_kg": 8,
                        "custo": 200,
                        "local": "tronco",
                        "custom": True,
                        "em_uso": True,
                    }
                ],
                "escudos": [
                    {
                        "slug": "custom_broquel",
                        "nome": "Broquel da mesa",
                        "bd": 1,
                        "rd": 5,
                        "peso_kg": 2,
                        "custom": True,
                        "em_uso": True,
                    }
                ],
                "armas": [
                    {
                        "slug": "custom_lamina_mesa",
                        "nome": "Lâmina da mesa",
                        "dano": "bal+1",
                        "tipo_dano": "corte",
                        "pericia": "Espada Curta",
                        "alcance_tipo": "corpo",
                        "st_min": 9,
                        "peso_kg": 1.2,
                        "custom": True,
                        "em_uso": True,
                    }
                ],
            }
        ),
    )
    assert r.status_code == 201, r.text
    extras = r.json()["extras"]
    assert extras["armaduras"][0]["nome"] == "Corselete da mesa"
    assert extras["armaduras"][0]["rd"] == 3
    assert extras["escudos"][0]["bd"] == 1
    assert extras["armas"][0]["dano"] == "bal+1"
    assert extras["armas"][0]["custom"] is True


def test_criar_personagem_persiste_montaria_e_veiculo(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            extras={
                "v": 1,
                "montarias_familiares": [
                    {
                        "slug": "custom_corcel_mesa",
                        "nome": "Corcel da mesa",
                        "tipo": "montaria",
                        "st": 21,
                        "dx": 9,
                        "iq": 3,
                        "ht": 11,
                        "pv": 21,
                        "pv_atual": 18,
                        "custom": True,
                        "em_uso": True,
                    }
                ],
                "veiculos": [
                    {
                        "slug": "custom_jipe_mesa",
                        "nome": "Jipe da mesa",
                        "pericia": "Condução/NT (Automóvel)",
                        "pv": 52,
                        "pv_atual": 40,
                        "rd": "4",
                        "custom": True,
                        "em_uso": True,
                    }
                ],
            }
        ),
    )
    assert r.status_code == 201, r.text
    extras = r.json()["extras"]
    assert extras["montarias_familiares"][0]["nome"] == "Corcel da mesa"
    assert extras["montarias_familiares"][0]["pv_atual"] == 18
    assert extras["veiculos"][0]["nome"] == "Jipe da mesa"
    assert extras["veiculos"][0]["pv_atual"] == 40


def test_catalogo_montarias_e_veiculos(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    mont = client.get("/api/v1/gurps/personagens/catalogo/montarias")
    assert mont.status_code == 200, mont.text
    assert mont.headers.get("cache-control") == "private, max-age=60"
    cavalo = next(i for i in mont.json()["itens"] if i.get("slug") == "cavalo_sela")
    assert cavalo["st"] == 21
    assert cavalo["custo"] == 1200
    gato = next(i for i in mont.json()["itens"] if i.get("slug") == "gato_domestico")
    assert gato["tipo"] == "familiar"

    vei = client.get("/api/v1/gurps/personagens/catalogo/veiculos")
    assert vei.status_code == 200, vei.text
    seda = next(i for i in vei.json()["itens"] if i.get("slug") == "seda_nt6")
    assert seda["pv"] == 46
    assert seda["pericia"] == "Condução/NT (Automóvel)"
    carroca = next(i for i in vei.json()["itens"] if i.get("slug") == "carroca")
    assert carroca["sem_forca_motriz"] is True
    assert carroca["st"] == 0


def test_criar_personagem_persiste_outros_itens(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            extras={
                "v": 1,
                "outros_itens": [
                    {"nome": "Mochila", "qtd": 1, "peso_kg": 1.5},
                    {"nome": "Flechas", "qtd": 20, "peso_kg": 0.05},
                ],
            }
        ),
    )
    assert r.status_code == 201, r.text
    itens = r.json()["extras"]["outros_itens"]
    assert len(itens) == 2
    assert itens[1]["nome"] == "Flechas"
    assert itens[1]["qtd"] == 20


def test_patch_extras_substitui_objeto(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    c = client.post("/api/v1/gurps/personagens", json=_payload_criar())
    pid = c.json()["id"]

    r = client.patch(
        f"/api/v1/gurps/personagens/{pid}",
        json={"extras": {"nota": "só isso", "v": 1}},
    )
    assert r.status_code == 200, r.text
    ex = r.json()["extras"]
    assert ex["nota"] == "só isso"
    assert "hit" not in ex


def test_criar_sem_nome_rejeita(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post("/api/v1/gurps/personagens", json={"nome": "  ", "tipo": "jogador"})
    assert r.status_code in (400, 422)
    r2 = client.post("/api/v1/gurps/personagens", json={"tipo": "jogador"})
    assert r2.status_code == 422


def test_criar_rejeita_extras_maior_que_limite(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    huge = {"k": "x" * (GURPS_EXTRAS_MAX_JSON_BYTES + 100)}
    r = client.post("/api/v1/gurps/personagens", json=_payload_criar(extras=huge))
    assert r.status_code == 422
    det = r.json().get("detail", "")
    assert isinstance(det, list) or "extras" in str(det).lower() or "65536" in str(det)


def test_jogador_nao_acessa_personagem_de_outro(gurps_personagens_db):
    SessionLocal, u1, u2 = gurps_personagens_db
    c1 = _build_client(SessionLocal, _usuario(u1))
    c = c1.post("/api/v1/gurps/personagens", json=_payload_criar(nome="Do dono 1"))
    pid = c.json()["id"]

    c2 = _build_client(SessionLocal, _usuario(u2))
    r = c2.get(f"/api/v1/gurps/personagens/{pid}")
    assert r.status_code == 403


def test_post_foto_atualiza_foto_url(gurps_personagens_db, monkeypatch, tmp_path):
    SessionLocal, u1, _ = gurps_personagens_db
    monkeypatch.setattr("app.services.file_service.settings.CLOUDINARY_CLOUD_NAME", "")
    monkeypatch.setattr("app.services.file_service.settings.CLOUDINARY_API_KEY", "")
    monkeypatch.setattr("app.services.file_service.settings.CLOUDINARY_API_SECRET", "")
    monkeypatch.setattr("app.services.file_service.settings.UPLOADS_DIR", tmp_path)
    monkeypatch.setattr("app.services.file_service.settings.MAX_FILE_SIZE", 1024 * 1024)
    monkeypatch.setattr(
        "app.services.file_service.settings.ALLOWED_EXTENSIONS", {".png"}
    )

    app = FastAPI()
    app.include_router(gurps_personagens_router, prefix="/api/v1")

    def _override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_usuario_atual] = lambda: _usuario(u1)
    app.dependency_overrides[get_file_service] = lambda: FileService()
    client = TestClient(app)

    c = client.post("/api/v1/gurps/personagens", json=_payload_criar(nome="Com Foto"))
    pid = c.json()["id"]

    png = b"\x89PNG\r\n\x1a\n" + (b"\x00" * 32)
    r = client.post(
        f"/api/v1/gurps/personagens/{pid}/foto",
        files={"foto": ("retrato.png", BytesIO(png), "image/png")},
    )
    assert r.status_code == 200, r.text
    url = r.json().get("foto_url")
    assert url
    assert "/uploads/" in url or url.startswith("http")

    r2 = client.get(f"/api/v1/gurps/personagens/{pid}")
    assert r2.json()["foto_url"] == url


def test_post_segunda_foto_remove_arquivo_anterior(
    gurps_personagens_db, monkeypatch, tmp_path
):
    SessionLocal, u1, _ = gurps_personagens_db
    monkeypatch.setattr("app.services.file_service.settings.CLOUDINARY_CLOUD_NAME", "")
    monkeypatch.setattr("app.services.file_service.settings.CLOUDINARY_API_KEY", "")
    monkeypatch.setattr("app.services.file_service.settings.CLOUDINARY_API_SECRET", "")
    monkeypatch.setattr("app.services.file_service.settings.UPLOADS_DIR", tmp_path)
    monkeypatch.setattr("app.services.file_service.settings.MAX_FILE_SIZE", 1024 * 1024)
    monkeypatch.setattr(
        "app.services.file_service.settings.ALLOWED_EXTENSIONS", {".png"}
    )

    app = FastAPI()
    app.include_router(gurps_personagens_router, prefix="/api/v1")

    def _override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_usuario_atual] = lambda: _usuario(u1)
    app.dependency_overrides[get_file_service] = lambda: FileService()
    client = TestClient(app)

    pid = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="Duas fotos"),
    ).json()["id"]

    png = b"\x89PNG\r\n\x1a\n" + (b"\x00" * 32)
    r1 = client.post(
        f"/api/v1/gurps/personagens/{pid}/foto",
        files={"foto": ("primeira.png", BytesIO(png), "image/png")},
    )
    assert r1.status_code == 200
    url1 = r1.json()["foto_url"]
    nome1 = Path(url1).name
    assert (tmp_path / nome1).is_file()

    r2 = client.post(
        f"/api/v1/gurps/personagens/{pid}/foto",
        files={"foto": ("segunda.png", BytesIO(png), "image/png")},
    )
    assert r2.status_code == 200
    url2 = r2.json()["foto_url"]
    assert url2 != url1
    assert not (tmp_path / nome1).exists(), "arquivo antigo deveria ter sido apagado"
    assert (tmp_path / Path(url2).name).is_file()


def test_listar_aceita_limit_500_para_campanhas_e_dashboard(gurps_personagens_db):
    """UI de campanhas pede limit=500; acima do teto antigo (200) gerava 422."""
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    r = client.get("/api/v1/gurps/personagens", params={"limit": 500})
    assert r.status_code == 200, r.text


def test_jogador_lista_apenas_próprios(gurps_personagens_db):
    SessionLocal, u1, u2 = gurps_personagens_db
    c1 = _build_client(SessionLocal, _usuario(u1))
    c2 = _build_client(SessionLocal, _usuario(u2))

    assert (
        c1.post("/api/v1/gurps/personagens", json=_payload_criar(nome="P1")).status_code
        == 201
    )
    assert (
        c2.post("/api/v1/gurps/personagens", json=_payload_criar(nome="P2")).status_code
        == 201
    )

    r1 = c1.get("/api/v1/gurps/personagens")
    assert r1.status_code == 200
    nomes1 = {p["nome"] for p in r1.json()}
    assert "P1" in nomes1
    assert "P2" not in nomes1

    r2 = c2.get("/api/v1/gurps/personagens")
    assert r2.status_code == 200
    nomes2 = {p["nome"] for p in r2.json()}
    assert "P2" in nomes2
    assert "P1" not in nomes2


def test_criar_calcula_vb_e_deslocamento_quando_omitidos(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="Calc", dx_valor=12, ht_valor=10),
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert float(body["velocidade_valor"]) == pytest.approx(5.5)
    assert body["deslocamento_valor"] == 5


def test_patch_ht_dx_recalcula_vb_e_deslocamento_quando_nao_override(
    gurps_personagens_db,
):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    pid = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="Recalc", dx_valor=10, ht_valor=10),
    ).json()["id"]

    r = client.patch(
        f"/api/v1/gurps/personagens/{pid}",
        json={"dx_valor": 14, "ht_valor": 10},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert float(body["velocidade_valor"]) == pytest.approx(6.0)
    assert body["deslocamento_valor"] == 6


def test_criar_default_pv_fad_por_st_ht_quando_omitidos(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="PVFAD", st_valor=12, ht_valor=11),
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["pvs_valor"] == 12
    assert body["fadiga_valor"] == 11
    assert body["pvs_atual"] == 12
    assert body["fadiga_atual"] == 11


def test_patch_st_ht_recalcula_maximos_sem_override(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    pid = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="RecalcPVFAD", st_valor=10, ht_valor=10),
    ).json()["id"]

    client.patch(
        f"/api/v1/gurps/personagens/{pid}",
        json={"pvs_atual": 6, "fadiga_atual": 5},
    )
    r = client.patch(
        f"/api/v1/gurps/personagens/{pid}", json={"st_valor": 8, "ht_valor": 9}
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["pvs_valor"] == 8
    assert body["fadiga_valor"] == 9
    assert body["pvs_atual"] == 6
    assert body["fadiga_atual"] == 5


def test_criar_default_von_per_por_iq_quando_omitidos(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="VonPer", iq_valor=13),
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["vontade_valor"] == 13
    assert body["percepcao_valor"] == 13


def test_patch_iq_recalcula_von_per_sem_override(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    pid = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="RecalcIQ", iq_valor=10),
    ).json()["id"]

    r = client.patch(f"/api/v1/gurps/personagens/{pid}", json={"iq_valor": 14})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["vontade_valor"] == 14
    assert body["percepcao_valor"] == 14


def test_criar_default_esquiva_por_vb_quando_omitida(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="EsquivaDefault", velocidade_valor=6.75),
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["esquiva"] == 9  # floor(6.75) + 3


def test_patch_vb_recalcula_esquiva_sem_override(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    pid = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="EsquivaRecalc", velocidade_valor=5.0),
    ).json()["id"]

    r = client.patch(
        f"/api/v1/gurps/personagens/{pid}", json={"velocidade_valor": 7.25}
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["esquiva"] == 10  # floor(7.25) + 3


def test_criar_default_dano_por_st_quando_omitido(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="DanoST", st_valor=13),
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["dano_impacto"] == "1d"
    assert body["dano_balanco"] == "2d-1"


def test_patch_st_recalcula_dano_sem_override(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    pid = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(nome="DanoRecalc", st_valor=10),
    ).json()["id"]

    r = client.patch(f"/api/v1/gurps/personagens/{pid}", json={"st_valor": 15})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["dano_impacto"] == "1d+1"
    assert body["dano_balanco"] == "2d+1"


def test_catalogo_pericias_lite_disponivel(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/pericias-lite")
    assert r.status_code == 200, r.text
    body = r.json()
    assert isinstance(body.get("itens"), list)
    nomes = {x.get("nome") for x in body["itens"]}
    assert "Briga" in nomes
    assert "Medicina" in nomes


def test_catalogo_lite_ficha_retorna_pericias_vantagens_desvantagens(
    gurps_personagens_db,
):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/lite-ficha")
    assert r.status_code == 200, r.text
    assert r.headers.get("cache-control") == "private, max-age=60"
    body = r.json()
    assert isinstance(body.get("pericias"), list) and len(body["pericias"]) >= 50
    assert isinstance(body.get("vantagens"), list) and len(body["vantagens"]) >= 50
    assert (
        isinstance(body.get("desvantagens"), list) and len(body["desvantagens"]) >= 50
    )
    assert body["pericias"][0].get("nome")
    assert "meta" in body and "custos_atributos" in body["meta"]
    assert "custos_pontos_fonte" in body["meta"]
    assert "fonte_listas_personagens_pdf" in body["meta"]
    assert body["meta"].get("catalogo_listas_origem") == "arquivos_json"
    assert body["meta"].get("catalogo_listas_counts", {}).get("pericias", 0) >= 50


def test_catalogo_lite_ficha_via_banco_apos_seed(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    esperado = montar_catalogo_de_arquivos()
    db = SessionLocal()
    try:
        repopular_catalogo_ficha_de_arquivos(db)
        db.commit()
    finally:
        db.close()

    client = _build_client(SessionLocal, _usuario(u1))
    r = client.get("/api/v1/gurps/personagens/catalogo/lite-ficha")
    assert r.status_code == 200, r.text
    body = r.json()
    assert len(body["pericias"]) == len(esperado["pericias"])
    assert {p["nome"] for p in body["pericias"]} == {
        p["nome"] for p in esperado["pericias"]
    }
    assert len(body["vantagens"]) == len(esperado["vantagens"])
    assert len(body["desvantagens"]) == len(esperado["desvantagens"])
    assert "custos_atributos" in body["meta"]
    assert "fonte_listas_personagens_pdf" in body["meta"]
    assert body["meta"].get("catalogo_listas_origem") == "postgres"


def _por_nome(itens, nome):
    for it in itens:
        if it.get("nome") == nome:
            return it
    return None


def test_catalogo_lite_ficha_contem_indulgente_e_pacifismo(gurps_personagens_db):
    """Regressão: entradas ausentes do sumário antigo (Módulo Personagens p.146/p.151)."""
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/lite-ficha")
    assert r.status_code == 200, r.text
    body = r.json()

    indulgente = _por_nome(body["desvantagens"], "Indulgente")
    assert indulgente is not None, "Indulgente ausente do catálogo"
    assert indulgente["custo"] == -15
    assert indulgente.get("autocontrole") is True
    assert indulgente.get("cost_model") == "fixo"

    pacifismo = _por_nome(body["desvantagens"], "Pacifismo")
    assert pacifismo is not None, "Pacifismo ausente do catálogo"
    assert pacifismo.get("cost_model") == "opcoes_discretas"
    opcoes = pacifismo.get("opcoes_custo") or []
    custos = sorted({o.get("custo") for o in opcoes if isinstance(o, dict)})
    assert -5 in custos and -10 in custos and -15 in custos and -30 in custos


def test_catalogo_lite_ficha_cost_model_por_nivel(gurps_personagens_db):
    """Traços leveled (Status, Carisma) devem expor custo_por_nivel."""
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    r = client.get("/api/v1/gurps/personagens/catalogo/lite-ficha")
    body = r.json()

    carisma = _por_nome(body["vantagens"], "Carisma")
    assert carisma and carisma.get("cost_model") == "por_nivel"
    assert carisma.get("custo_por_nivel") == 5

    status_v = _por_nome(body["vantagens"], "Status")
    assert status_v and status_v.get("cost_model") == "por_nivel"
    assert status_v.get("custo_por_nivel") == 5

    status_d = _por_nome(body["desvantagens"], "Status")
    assert status_d and status_d.get("cost_model") == "por_nivel"
    assert status_d.get("custo_por_nivel") == -5


def test_catalogo_lite_ficha_preserva_meta_custo_no_banco(gurps_personagens_db):
    """Após seed, `meta_custo` deve reaparecer nas respostas (cost_model, opcoes_custo)."""
    SessionLocal, u1, _ = gurps_personagens_db
    db = SessionLocal()
    try:
        repopular_catalogo_ficha_de_arquivos(db)
        db.commit()
    finally:
        db.close()

    client = _build_client(SessionLocal, _usuario(u1))
    r = client.get("/api/v1/gurps/personagens/catalogo/lite-ficha")
    body = r.json()
    assert body["meta"].get("catalogo_listas_origem") == "postgres"

    pacifismo = _por_nome(body["desvantagens"], "Pacifismo")
    assert pacifismo and pacifismo.get("cost_model") == "opcoes_discretas"
    assert isinstance(pacifismo.get("opcoes_custo"), list)

    indulgente = _por_nome(body["desvantagens"], "Indulgente")
    assert indulgente and indulgente.get("autocontrole") is True


def test_catalogo_equipamentos_lite_traz_armadura_e_arma(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/equipamentos")
    assert r.status_code == 200, r.text
    assert r.headers.get("cache-control") == "private, max-age=60"
    body = r.json()
    assert any(
        a.get("slug") == "cota_malha" and a.get("rd") == 4 for a in body["armaduras"]
    )
    assert any(
        e.get("slug") == "escudo_medio" and e.get("bd") == 2 for e in body["escudos"]
    )
    assert any(w.get("slug") == "lanca" for w in body["armas"])
    arco = next(w for w in body["armas"] if w.get("slug") == "arco_longo")
    assert arco.get("prec") == 3
    assert arco.get("cdt") == "1"
    assert arco.get("tiros") == "1(2)"
    assert arco.get("peso_kg") == 1.5
    assert arco.get("pericia") == "Arco"
    cota = next(a for a in body["armaduras"] if a.get("slug") == "cota_malha")
    assert cota.get("custo") == 645
    assert cota.get("peso_kg") == 29


def test_catalogo_fantasy_traz_racas_de_yrth(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/fantasy")
    assert r.status_code == 200, r.text
    body = r.json()
    slugs = {item["slug"] for item in body["racas"]}
    assert {"humano", "elfo", "anao", "orc", "halfling", "anao_4e"} <= slugs
    elfo = next(item for item in body["racas"] if item["slug"] == "elfo")
    assert elfo["custo"] == 40
    assert elfo["mods"]["dx"] == 1
    assert elfo["pagina"] == 120
    templates = {item["slug"] for item in body.get("templates") or []}
    assert {"assassino", "clerigo", "paladino"} <= templates
    criaturas = {item["slug"] for item in body.get("criaturas") or []}
    assert "dragao_adulto" in criaturas
    mana = {item["slug"] for item in body.get("mana_niveis") or []}
    assert {"baixo", "normal", "alto"} <= mana


def test_criar_rejeita_pericia_lite_sem_pre_requisito(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            nome="Sem prereq",
            iq_valor=10,
            pericias=[{"nome": "Medicina", "tipo": "D", "nh": 10, "custo": 1}],
        ),
    )
    assert r.status_code in (400, 422), r.text
    assert "medicina" in str(r.json().get("detail", "")).lower()


def test_criar_aceita_pericia_lite_com_pre_requisito(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            nome="Com prereq",
            iq_valor=12,
            pericias=[{"nome": "Medicina", "tipo": "D", "nh": 12, "custo": 2}],
        ),
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert any(p["nome"] == "Medicina" for p in body.get("pericias", []))


def test_criar_rejeita_vantagem_sem_pre_requisito(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            nome="Sem HT",
            ht_valor=9,
            vantagens=[{"nome": "Recuperação Acelerada", "custo": 5}],
        ),
    )
    assert r.status_code in (400, 422), r.text
    assert "ht 10+" in str(r.json().get("detail", "")).lower()


def test_criar_aceita_vantagem_com_pre_requisito(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.post(
        "/api/v1/gurps/personagens",
        json=_payload_criar(
            nome="Com HT",
            ht_valor=10,
            vantagens=[{"nome": "Recuperação Acelerada", "custo": 5}],
        ),
    )
    assert r.status_code == 201, r.text
    assert any(
        v["nome"] == "Recuperação Acelerada" for v in r.json().get("vantagens", [])
    )


def test_catalogo_lite_ficha_traz_prerequisito_e_voo(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/lite-ficha")
    assert r.status_code == 200, r.text
    body = r.json()
    recup = _por_nome(body["vantagens"], "Recuperação Acelerada")
    assert recup is not None
    assert recup.get("pre_requisitos_resumo") == "HT 10+"
    assert _por_nome(body["vantagens"], "Voo") is not None
    assert _por_nome(body["vantagens"], "Possessão") is not None


def test_catalogo_bestiario_traz_lobo_e_dragao(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))

    r = client.get("/api/v1/gurps/personagens/catalogo/bestiario", params={"q": "lobo"})
    assert r.status_code == 200, r.text
    body = r.json()
    slugs = {item["slug"] for item in body["itens"]}
    assert "lobo_atroz" in slugs

    r2 = client.get("/api/v1/gurps/personagens/catalogo/bestiario/dragao_negro_adulto")
    assert r2.status_code == 200, r2.text
    dragao = r2.json()
    assert dragao["st"] == 35
    assert dragao["rd"] == 18
    assert dragao["ataques"]


def test_jogador_nao_importa_bestiario(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    r = client.post(
        "/api/v1/gurps/personagens/importar-bestiario",
        json={"slug": "lobo_atroz"},
    )
    assert r.status_code == 400


def test_mestre_importa_lobo_atroz(gurps_mestre_e_jogadores_db):
    SessionLocal, mestre, _, _ = gurps_mestre_e_jogadores_db
    client = _build_client(SessionLocal, _usuario(mestre))
    r = client.post(
        "/api/v1/gurps/personagens/importar-bestiario",
        json={"slug": "lobo_atroz", "nome": "Lobo da mata"},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["tipo"] == "monstro"
    assert body["nome"] == "Lobo da mata"
    assert body["st_valor"] == 29
    assert body["extras"]["rd"] == 3
    assert body["extras"]["bestiario_slug"] == "lobo_atroz"


def test_mestre_importa_modelo_vampiro_sobre_humano(gurps_mestre_e_jogadores_db):
    SessionLocal, mestre, _, _ = gurps_mestre_e_jogadores_db
    client = _build_client(SessionLocal, _usuario(mestre))
    r = client.post(
        "/api/v1/gurps/personagens/importar-bestiario",
        json={"slug": "vampiro", "base_slug": "humano_padrao"},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["tipo"] == "monstro"
    assert body["st_valor"] == 16
    assert body["dx_valor"] == 12
    assert body["extras"]["bestiario_modelo"] is True
    assert body["extras"]["bestiario_base"] == "humano_padrao"


def test_mestre_importa_lacedon_sobre_carnical(gurps_mestre_e_jogadores_db):
    SessionLocal, mestre, _, _ = gurps_mestre_e_jogadores_db
    client = _build_client(SessionLocal, _usuario(mestre))
    r = client.post(
        "/api/v1/gurps/personagens/importar-bestiario",
        json={"slug": "lacedon"},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["st_valor"] == 13
    assert body["extras"]["bestiario_base"] == "carnical"


def test_jogador_nao_importa_fantasy_criatura(gurps_personagens_db):
    SessionLocal, u1, _ = gurps_personagens_db
    client = _build_client(SessionLocal, _usuario(u1))
    r = client.post(
        "/api/v1/gurps/personagens/importar-fantasy-criatura",
        json={"slug": "dragao_adulto"},
    )
    assert r.status_code == 400


def test_mestre_importa_dragao_adulto_fantasy(gurps_mestre_e_jogadores_db):
    SessionLocal, mestre, _, _ = gurps_mestre_e_jogadores_db
    client = _build_client(SessionLocal, _usuario(mestre))
    r = client.post(
        "/api/v1/gurps/personagens/importar-fantasy-criatura",
        json={"slug": "dragao_adulto", "nome": "Dragão da serra"},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["tipo"] == "npc"
    assert body["nome"] == "Dragão da serra"
    assert body["st_valor"] == 32
    assert body["extras"]["fantasy_criatura_slug"] == "dragao_adulto"
    assert body["extras"]["rd"] == 3
    assert body["dano_impacto"] == "2d"


def test_mestre_importa_template_assassino_fantasy(gurps_mestre_e_jogadores_db):
    SessionLocal, mestre, _, _ = gurps_mestre_e_jogadores_db
    client = _build_client(SessionLocal, _usuario(mestre))
    r = client.post(
        "/api/v1/gurps/personagens/importar-fantasy-template",
        json={"slug": "assassino", "nome": "Sombra de Yrth"},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["tipo"] == "npc"
    assert body["nome"] == "Sombra de Yrth"
    assert body["conceito"] == "Assassino"
    assert body["pontos_total"] == 125
    assert body["extras"]["template_fantasy"] == "assassino"
