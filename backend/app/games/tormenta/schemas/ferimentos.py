"""Contratos de descanso e ferimentos Tormenta 20."""

from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.games.tormenta.schemas.personagem import TormentaPersonagemResponse


class TormentaDescansoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    qualidade: str = Field(
        ...,
        description="ruim | normal | confortavel | luxuosa",
        max_length=20,
    )


class TormentaFerimentosAcaoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed: Optional[int] = Field(None, ge=0, le=2_147_483_647)


class TormentaDescansoResponse(BaseModel):
    personagem: TormentaPersonagemResponse
    qualidade: str
    recuperacao: int
    pv_recuperados: int
    pa_recuperados: int
    estado: str
    ferimentos: Dict[str, Any]


class TormentaFerimentosResponse(BaseModel):
    personagem: TormentaPersonagemResponse
    estado: str
    ferimentos: Dict[str, Any]
    teste: Optional[Dict[str, Any]] = None
