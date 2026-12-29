"""Domínio de Heróis de Arton — persistência da regra opcional HA-8h."""

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    false,
    true,
)
from sqlalchemy.sql import func

from app.shared.core.database import Base


class TormentaDominio(Base):
    __tablename__ = "tormenta_dominios"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False, index=True)
    personagem_id = Column(
        Integer, ForeignKey("tormenta_personagens.id"), nullable=True, index=True
    )
    campanha_id = Column(
        Integer, ForeignKey("tormenta_campanhas.id"), nullable=True, index=True
    )
    nome = Column(String(120), nullable=False)
    regente_nome = Column(String(120), nullable=True)
    terreno = Column(String(40), nullable=False)
    corte = Column(String(40), nullable=False, default="inexistente")
    popularidade = Column(String(40), nullable=True, default="tolerado")
    nivel = Column(Integer, nullable=False, default=1)
    tesouro_lo = Column(Integer, nullable=False, default=0)
    fortificacao = Column(Integer, nullable=False, default=0)
    mistico = Column(Boolean, nullable=False, default=False, server_default=false())
    rio_ou_mar = Column(Boolean, nullable=False, default=False, server_default=false())
    elemento_mistico = Column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    raca_natureza = Column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    raca_subterraneo = Column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    construcoes_json = Column(JSON, nullable=True, default=list)
    turnos_json = Column(JSON, nullable=True, default=list)
    eventos_json = Column(JSON, nullable=True, default=list)
    ativo = Column(Boolean, nullable=False, default=True, server_default=true())
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
