"""Regras de negócio — Domínios Tormenta HA-8h."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.games.tormenta.models.campanha import TormentaCampanha
from app.games.tormenta.models.dominio import TormentaDominio
from app.games.tormenta.models.personagem import TormentaPersonagem
from app.games.tormenta.repositories.dominio_repository import TormentaDominioRepository
from app.games.tormenta.rules.dominios_t20 import validar_dominio_payload
from app.games.tormenta.rules.turno_dominio_t20 import (
    aplicar_turno_dominio,
    tropas_atuais,
)
from app.repositories.base import commit_with_rollback
from app.shared.exceptions.custom_exceptions import ArenaBaseException, DadosInvalidos
from app.shared.models.usuario import PerfilUsuario, Usuario


class TormentaDominioService:
    def __init__(self, repo: TormentaDominioRepository):
        self.repo = repo

    def _e_admin(self, usuario: Usuario) -> bool:
        return usuario.perfil == PerfilUsuario.ADMINISTRADOR

    def _pode_mestrar(self, usuario: Usuario) -> bool:
        if usuario.perfil in (PerfilUsuario.ADMINISTRADOR, PerfilUsuario.MESTRE):
            return True
        row = (
            self.repo.db.query(TormentaCampanha.id)
            .filter(TormentaCampanha.mestre_id == usuario.id)
            .limit(1)
            .scalar()
        )
        return isinstance(row, int)

    def _assert_personagem(
        self, usuario: Usuario, personagem_id: Optional[int]
    ) -> Optional[TormentaPersonagem]:
        if personagem_id is None:
            return None
        pers = (
            self.repo.db.query(TormentaPersonagem)
            .filter(TormentaPersonagem.id == int(personagem_id))
            .first()
        )
        if not pers:
            raise ArenaBaseException("Personagem nao encontrado", status_code=404)
        if self._e_admin(usuario) or self._pode_mestrar(usuario):
            return pers
        if pers.dono_id != usuario.id:
            raise ArenaBaseException("Sem permissao neste personagem", status_code=403)
        return pers

    def _assert_campanha(self, usuario: Usuario, campanha_id: Optional[int]) -> None:
        if campanha_id is None:
            return
        camp = (
            self.repo.db.query(TormentaCampanha)
            .filter(TormentaCampanha.id == int(campanha_id))
            .first()
        )
        if not camp:
            raise ArenaBaseException("Campanha nao encontrada", status_code=404)
        if self._e_admin(usuario) or camp.mestre_id == usuario.id:
            return
        raise ArenaBaseException("Sem permissao nesta campanha", status_code=403)

    def _pode_ver(self, usuario: Usuario, dominio: TormentaDominio) -> bool:
        if self._e_admin(usuario) or dominio.usuario_id == usuario.id:
            return True
        if dominio.personagem_id:
            pers = (
                self.repo.db.query(TormentaPersonagem)
                .filter(TormentaPersonagem.id == dominio.personagem_id)
                .first()
            )
            if pers and pers.dono_id == usuario.id:
                return True
        if dominio.campanha_id:
            camp = (
                self.repo.db.query(TormentaCampanha)
                .filter(TormentaCampanha.id == dominio.campanha_id)
                .first()
            )
            if camp and camp.mestre_id == usuario.id:
                return True
        return False

    def _serializar(self, dominio: TormentaDominio) -> Dict[str, Any]:
        return {
            "id": dominio.id,
            "usuario_id": dominio.usuario_id,
            "personagem_id": dominio.personagem_id,
            "campanha_id": dominio.campanha_id,
            "nome": dominio.nome,
            "regente_nome": dominio.regente_nome,
            "terreno": dominio.terreno,
            "corte": dominio.corte,
            "popularidade": dominio.popularidade,
            "nivel": dominio.nivel,
            "tesouro_lo": dominio.tesouro_lo,
            "fortificacao": dominio.fortificacao,
            "mistico": bool(dominio.mistico),
            "rio_ou_mar": bool(dominio.rio_ou_mar),
            "elemento_mistico": bool(dominio.elemento_mistico),
            "raca_natureza": bool(dominio.raca_natureza),
            "raca_subterraneo": bool(dominio.raca_subterraneo),
            "construcoes": list(dominio.construcoes_json or []),
            "turnos": list(dominio.turnos_json or []),
            "tropas": tropas_atuais(list(dominio.turnos_json or [])),
            "eventos": list(dominio.eventos_json or []),
            "ativo": bool(dominio.ativo),
            "created_at": dominio.created_at,
            "updated_at": dominio.updated_at,
        }

    def listar(
        self,
        usuario: Usuario,
        *,
        personagem_id: Optional[int] = None,
        campanha_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        if self._e_admin(usuario):
            rows = self.repo.listar(
                personagem_id=personagem_id, campanha_id=campanha_id
            )
        else:
            rows = self.repo.listar(
                usuario_id=usuario.id,
                personagem_id=personagem_id,
                campanha_id=campanha_id,
            )
            if personagem_id is not None:
                extra = self.repo.listar(personagem_id=personagem_id)
                vistos = {r.id for r in rows}
                rows.extend(
                    [
                        r
                        for r in extra
                        if r.id not in vistos and self._pode_ver(usuario, r)
                    ]
                )
        return [self._serializar(r) for r in rows]

    def obter(self, usuario: Usuario, dominio_id: int) -> Dict[str, Any]:
        dominio = self.repo.obter_por_id(dominio_id)
        if not dominio or not dominio.ativo or not self._pode_ver(usuario, dominio):
            raise ArenaBaseException("Dominio nao encontrado", status_code=404)
        return self._serializar(dominio)

    def criar(self, usuario: Usuario, payload: Dict[str, Any]) -> Dict[str, Any]:
        dados = validar_dominio_payload(payload)
        self._assert_personagem(usuario, payload.get("personagem_id"))
        self._assert_campanha(usuario, payload.get("campanha_id"))
        dominio = TormentaDominio(
            usuario_id=usuario.id,
            personagem_id=payload.get("personagem_id"),
            campanha_id=payload.get("campanha_id"),
            nome=dados["nome"],
            regente_nome=dados["regente_nome"],
            terreno=dados["terreno"],
            corte=dados["corte"],
            popularidade=dados["popularidade"],
            nivel=dados["nivel"],
            tesouro_lo=dados["tesouro_lo"],
            fortificacao=dados["fortificacao"],
            mistico=dados["mistico"],
            rio_ou_mar=dados["rio_ou_mar"],
            elemento_mistico=dados["elemento_mistico"],
            raca_natureza=dados["raca_natureza"],
            raca_subterraneo=dados["raca_subterraneo"],
            construcoes_json=dados["construcoes"],
            turnos_json=[],
            eventos_json=[],
            ativo=True,
        )
        self.repo.db.add(dominio)
        commit_with_rollback(self.repo.db)
        self.repo.db.refresh(dominio)
        return self._serializar(dominio)

    def atualizar(
        self, usuario: Usuario, dominio_id: int, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        dominio = self.repo.obter_por_id(dominio_id)
        if not dominio or not dominio.ativo or not self._pode_ver(usuario, dominio):
            raise ArenaBaseException("Dominio nao encontrado", status_code=404)
        if dominio.usuario_id != usuario.id and not self._e_admin(usuario):
            if not self._pode_mestrar(usuario):
                raise ArenaBaseException("Sem permissao neste dominio", status_code=403)
        atual = {
            "nome": payload.get("nome", dominio.nome),
            "terreno": payload.get("terreno", dominio.terreno),
            "corte": payload.get("corte", dominio.corte),
            "popularidade": payload.get("popularidade", dominio.popularidade),
            "nivel": payload.get("nivel", dominio.nivel),
            "tesouro_lo": payload.get("tesouro_lo", dominio.tesouro_lo),
            "fortificacao": payload.get("fortificacao", dominio.fortificacao),
            "mistico": payload.get("mistico", dominio.mistico),
            "rio_ou_mar": payload.get("rio_ou_mar", dominio.rio_ou_mar),
            "elemento_mistico": payload.get(
                "elemento_mistico", dominio.elemento_mistico
            ),
            "raca_natureza": payload.get("raca_natureza", dominio.raca_natureza),
            "raca_subterraneo": payload.get(
                "raca_subterraneo", dominio.raca_subterraneo
            ),
            "construcoes": payload.get("construcoes", dominio.construcoes_json or []),
            "regente_nome": payload.get("regente_nome", dominio.regente_nome),
        }
        dados = validar_dominio_payload(atual)
        if "personagem_id" in payload:
            self._assert_personagem(usuario, payload.get("personagem_id"))
            dominio.personagem_id = payload.get("personagem_id")
        if "campanha_id" in payload:
            self._assert_campanha(usuario, payload.get("campanha_id"))
            dominio.campanha_id = payload.get("campanha_id")
        dominio.nome = dados["nome"]
        dominio.regente_nome = dados["regente_nome"]
        dominio.terreno = dados["terreno"]
        dominio.corte = dados["corte"]
        dominio.popularidade = dados["popularidade"]
        dominio.nivel = dados["nivel"]
        dominio.tesouro_lo = dados["tesouro_lo"]
        dominio.fortificacao = dados["fortificacao"]
        dominio.mistico = dados["mistico"]
        dominio.rio_ou_mar = dados["rio_ou_mar"]
        dominio.elemento_mistico = dados["elemento_mistico"]
        dominio.raca_natureza = dados["raca_natureza"]
        dominio.raca_subterraneo = dados["raca_subterraneo"]
        dominio.construcoes_json = dados["construcoes"]
        turno = payload.get("turno")
        if turno is not None:
            if not isinstance(turno, dict):
                raise DadosInvalidos("Turno de domínio inválido")
            turnos = list(dominio.turnos_json or [])
            estado = {
                "terreno": dominio.terreno,
                "corte": dominio.corte,
                "popularidade": dominio.popularidade,
                "nivel": dominio.nivel,
                "tesouro_lo": dominio.tesouro_lo,
                "mistico": bool(dominio.mistico),
                "rio_ou_mar": bool(dominio.rio_ou_mar),
                "elemento_mistico": bool(dominio.elemento_mistico),
                "raca_natureza": bool(dominio.raca_natureza),
                "raca_subterraneo": bool(dominio.raca_subterraneo),
                "construcoes": list(dominio.construcoes_json or []),
                "turnos": turnos,
                "tropas": tropas_atuais(turnos),
            }
            novo, registro = aplicar_turno_dominio(estado, turno)
            dominio.corte = novo["corte"]
            dominio.popularidade = novo["popularidade"]
            dominio.nivel = novo["nivel"]
            dominio.tesouro_lo = novo["tesouro_lo"]
            dominio.construcoes_json = novo["construcoes"]
            turnos.append(registro)
            dominio.turnos_json = turnos
        if payload.get("ativo") is False:
            dominio.ativo = False
        commit_with_rollback(self.repo.db)
        self.repo.db.refresh(dominio)
        return self._serializar(dominio)
