"""gurps campanha mana_nivel

Revision ID: r3s4t5u6v7w8
Revises: q2r3s4t5u6v7
Create Date: 2026-12-28
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "r3s4t5u6v7w8"
down_revision: Union[str, None] = "q2r3s4t5u6v7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _tem_coluna(tabela: str, coluna: str) -> bool:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if tabela not in inspector.get_table_names():
        return False
    return any(c["name"] == coluna for c in inspector.get_columns(tabela))


def upgrade() -> None:
    if not _tem_coluna("gurps_campanhas", "mana_nivel"):
        op.add_column(
            "gurps_campanhas",
            sa.Column(
                "mana_nivel",
                sa.String(length=20),
                nullable=False,
                server_default="",
            ),
        )


def downgrade() -> None:
    if _tem_coluna("gurps_campanhas", "mana_nivel"):
        op.drop_column("gurps_campanhas", "mana_nivel")
