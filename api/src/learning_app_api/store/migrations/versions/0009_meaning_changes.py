"""When a card last changed its meaning: an older rating, sent late, does not count any more.
Only adds: the previous version of the app ignores the column."""

import sqlalchemy as sa
from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("cards", sa.Column("meaning_changed_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("cards", "meaning_changed_at")
