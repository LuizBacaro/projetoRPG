"""Schemas — Domínios Tormenta HA-8h."""

from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class TormentaDominioCreate(BaseModel):
    nome: str = Field(..., max_length=120)
    personagem_id: Optional[int] = None
    campanha_id: Optional[int] = None
    regente_nome: Optional[str] = Field(None, max_length=120)
    terreno: str = Field(..., max_length=40)
    corte: str = Field("inexistente", max_length=40)
    popularidade: Optional[str] = Field("tolerado", max_length=40)
    nivel: int = Field(1, ge=1, le=7)
    tesouro_lo: int = Field(0, ge=0)
    fortificacao: int = Field(0, ge=0)
    mistico: bool = False
    rio_ou_mar: bool = False
    elemento_mistico: bool = False
    raca_natureza: bool = False
    raca_subterraneo: bool = False
    construcoes: Optional[List[str]] = None


class TormentaDominioUpdate(BaseModel):
    nome: Optional[str] = Field(None, max_length=120)
    personagem_id: Optional[int] = None
    campanha_id: Optional[int] = None
    regente_nome: Optional[str] = Field(None, max_length=120)
    terreno: Optional[str] = Field(None, max_length=40)
    corte: Optional[str] = Field(None, max_length=40)
    popularidade: Optional[str] = Field(None, max_length=40)
    nivel: Optional[int] = Field(None, ge=1, le=7)
    tesouro_lo: Optional[int] = Field(None, ge=0)
    fortificacao: Optional[int] = Field(None, ge=0)
    mistico: Optional[bool] = None
    rio_ou_mar: Optional[bool] = None
    elemento_mistico: Optional[bool] = None
    raca_natureza: Optional[bool] = None
    raca_subterraneo: Optional[bool] = None
    construcoes: Optional[List[str]] = None
    turno: Optional[dict[str, Any]] = None
    ativo: Optional[bool] = None


class TormentaDominioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    personagem_id: Optional[int] = None
    campanha_id: Optional[int] = None
    nome: str
    regente_nome: Optional[str] = None
    terreno: str
    corte: str
    popularidade: Optional[str] = None
    nivel: int
    tesouro_lo: int
    fortificacao: int
    mistico: bool
    rio_ou_mar: bool
    elemento_mistico: bool
    raca_natureza: bool
    raca_subterraneo: bool
    construcoes: List[str] = Field(default_factory=list)
    turnos: List[Any] = Field(default_factory=list)
    tropas: dict[str, int] = Field(default_factory=dict)
    eventos: List[Any] = Field(default_factory=list)
    ativo: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
