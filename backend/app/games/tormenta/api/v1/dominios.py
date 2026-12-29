"""HTTP — Domínios Tormenta HA-8h."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_tormenta_dominio_service
from app.games.tormenta.schemas.dominio import (
    TormentaDominioCreate,
    TormentaDominioResponse,
    TormentaDominioUpdate,
)
from app.games.tormenta.services.dominio_service import TormentaDominioService
from app.shared.core.deps import get_usuario_atual, requer_game_tormenta
from app.shared.exceptions.custom_exceptions import ArenaBaseException, DadosInvalidos
from app.shared.models.usuario import Usuario

router = APIRouter(
    prefix="/tormenta/dominios",
    tags=["Tormenta — Domínios"],
    dependencies=[Depends(requer_game_tormenta)],
)


@router.get("", response_model=list[TormentaDominioResponse])
def listar(
    personagem_id: Optional[int] = Query(None),
    campanha_id: Optional[int] = Query(None),
    service: TormentaDominioService = Depends(get_tormenta_dominio_service),
    usuario: Usuario = Depends(get_usuario_atual),
):
    return service.listar(usuario, personagem_id=personagem_id, campanha_id=campanha_id)


@router.post(
    "",
    response_model=TormentaDominioResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar(
    payload: TormentaDominioCreate,
    service: TormentaDominioService = Depends(get_tormenta_dominio_service),
    usuario: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.criar(usuario, payload.model_dump())
    except DadosInvalidos as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    except ArenaBaseException as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/{dominio_id}", response_model=TormentaDominioResponse)
def obter(
    dominio_id: int,
    service: TormentaDominioService = Depends(get_tormenta_dominio_service),
    usuario: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.obter(usuario, dominio_id)
    except ArenaBaseException as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.patch("/{dominio_id}", response_model=TormentaDominioResponse)
def atualizar(
    dominio_id: int,
    payload: TormentaDominioUpdate,
    service: TormentaDominioService = Depends(get_tormenta_dominio_service),
    usuario: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.atualizar(
            usuario, dominio_id, payload.model_dump(exclude_unset=True)
        )
    except DadosInvalidos as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    except ArenaBaseException as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
