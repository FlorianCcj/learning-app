"""A deck and its reports keep who had the role of creator before: they never see these reports
(D-73, D-151, #54). Only adds columns with a default in the database: the previous version
ignores them."""

import sqlalchemy as sa
from alembic import op

revision = "0026"
down_revision = "0025"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for table in ("decks", "reports"):
        op.add_column(
            table, sa.Column("former_creator_ids", sa.JSON(), server_default="[]", nullable=False)
        )


def downgrade() -> None:
    for table in ("reports", "decks"):
        op.drop_column(table, "former_creator_ids")
