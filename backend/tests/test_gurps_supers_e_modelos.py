"""Catálogo Supers, modelos do bestiário e raças Fantasy 4E."""

from app.games.gurps.catalogs.fantasy_catalog import carregar_catalogo_fantasy
from app.games.gurps.catalogs.supers_catalog import carregar_catalogo_supers
from app.games.gurps.rules.bestiario_import import mapear_bestiario_para_create


def test_catalogo_supers_traz_voo_e_absorcao():
    data = carregar_catalogo_supers()
    nomes = {item["nome"] for item in data.get("vantagens") or []}
    assert "Absorção" in nomes
    assert "Vôo" in nomes
    ampl = {item["nome"] for item in data.get("amplificacoes") or []}
    lim = {item["nome"] for item in data.get("limitacoes") or []}
    poderes = {item["nome"] for item in data.get("poderes") or []}
    assert "Corte" in ampl
    assert "Sem Projeção" in lim
    assert "Bola de Fogo" in poderes


def test_fantasy_inclui_modelos_raciais_4e():
    racas = carregar_catalogo_fantasy().get("racas") or []
    slugs = {item["slug"] for item in racas}
    assert {"anao_4e", "dragao_4e", "felinoide_4e", "vampiro_4e"} <= slugs
    anao = next(item for item in racas if item["slug"] == "anao_4e")
    assert anao["custo"] == 35
    assert anao["mods"]["ht"] == 1


def test_esqueleto_sobre_humano_aplica_mods():
    payload = mapear_bestiario_para_create("esqueleto", base_slug="humano_padrao")
    assert payload.st_valor == 9
    assert payload.dx_valor == 12
    assert payload.iq_valor == 8
    assert payload.extras["bestiario_modelo"] is True
