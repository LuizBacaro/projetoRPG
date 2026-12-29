"""Repository — Domínios Tormenta HA-8h."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app.games.tormenta.models.dominio import TormentaDominio
from app.repositories.base import BaseRepository


class TormentaDominioRepository(BaseRepository[TormentaDominio]):
    def __init__(self, db: Session):
        super().__init__(TormentaDominio, db)

    def listar(
        self,
        *,
        usuario_id: Optional[int] = None,
        personagem_id: Optional[int] = None,
        campanha_id: Optional[int] = None,
    ) -> List[TormentaDominio]:
        q = self.db.query(TormentaDominio).filter(TormentaDominio.ativo.is_(True))
        if usuario_id is not None:
            q = q.filter(TormentaDominio.usuario_id == usuario_id)
        if personagem_id is not None:
            q = q.filter(TormentaDominio.personagem_id == personagem_id)
        if campanha_id is not None:
            q = q.filter(TormentaDominio.campanha_id == campanha_id)
        return q.order_by(TormentaDominio.nome.asc(), TormentaDominio.id.asc()).all()

    def obter_por_id(self, dominio_id: int) -> Optional[TormentaDominio]:
        return (
            self.db.query(TormentaDominio)
            .filter(TormentaDominio.id == dominio_id)
            .first()
        )
