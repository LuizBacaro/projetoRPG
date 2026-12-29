"""tormenta dominios HA-8h

Revision ID: s4t5u6v7w8x9
Revises: r3s4t5u6v7w8
Create Date: 2026-12-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "s4t5u6v7w8x9"
down_revision: Union[str, None] = "r3s4t5u6v7w8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _tem_tabela(nome: str) -> bool:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return nome in inspector.get_table_names()


def upgrade() -> None:
    if _tem_tabela("tormenta_dominios"):
        return
    op.create_table(
        "tormenta_dominios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "usuario_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=False
        ),
        sa.Column(
            "personagem_id",
            sa.Integer(),
            sa.ForeignKey("tormenta_personagens.id"),
            nullable=True,
        ),
        sa.Column(
            "campanha_id",
            sa.Integer(),
            sa.ForeignKey("tormenta_campanhas.id"),
            nullable=True,
        ),
        sa.Column("nome", sa.String(length=120), nullable=False),
        sa.Column("regente_nome", sa.String(length=120), nullable=True),
        sa.Column("terreno", sa.String(length=40), nullable=False),
        sa.Column(
            "corte", sa.String(length=40), nullable=False, server_default="inexistente"
        ),
        sa.Column("popularidade", sa.String(length=40), nullable=True),
        sa.Column("nivel", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("tesouro_lo", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("fortificacao", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("mistico", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "rio_ou_mar", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "elemento_mistico", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "raca_natureza", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column(
            "raca_subterraneo", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.Column("construcoes_json", sa.JSON(), nullable=True),
        sa.Column("turnos_json", sa.JSON(), nullable=True),
        sa.Column("eventos_json", sa.JSON(), nullable=True),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_tormenta_dominios_usuario_id", "tormenta_dominios", ["usuario_id"]
    )
    op.create_index(
        "ix_tormenta_dominios_personagem_id", "tormenta_dominios", ["personagem_id"]
    )
    op.create_index(
        "ix_tormenta_dominios_campanha_id", "tormenta_dominios", ["campanha_id"]
    )


def downgrade() -> None:
    if not _tem_tabela("tormenta_dominios"):
        return
    op.drop_index("ix_tormenta_dominios_campanha_id", table_name="tormenta_dominios")
    op.drop_index("ix_tormenta_dominios_personagem_id", table_name="tormenta_dominios")
    op.drop_index("ix_tormenta_dominios_usuario_id", table_name="tormenta_dominios")
    op.drop_table("tormenta_dominios")
