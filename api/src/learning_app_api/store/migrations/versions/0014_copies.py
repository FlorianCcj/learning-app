"""Where a copy comes from, and who added the cards shared one by one to their reviews. Only
adds."""

import sqlalchemy as sa
from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("decks", sa.Column("copied_from", sa.String(), nullable=True))
    op.add_column("cards", sa.Column("copied_from", sa.String(), nullable=True))
    op.add_column("users", sa.Column("shared_cards_added_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "shared_cards_added_at")
    op.drop_column("cards", "copied_from")
    op.drop_column("decks", "copied_from")
