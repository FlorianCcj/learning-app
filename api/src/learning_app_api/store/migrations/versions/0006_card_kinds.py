"""Cards asked both ways or with holes. Cards that exist ask their front, as before. Only adds:
the previous version of the app would show the new kinds as plain cards."""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("cards", sa.Column("kind", sa.String(), nullable=False, server_default="one_way"))


def downgrade() -> None:
    op.drop_column("cards", "kind")
