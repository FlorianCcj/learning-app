"""When a deleted deck is erased, and the cards that someone keeps from a deck that is gone. Only
adds."""

import sqlalchemy as sa
from alembic import op

from learning_app_api.store.cascade import delete_rows

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("decks", sa.Column("erase_at", sa.DateTime(), nullable=True))
    op.add_column("decks", sa.Column("kept", sa.Integer(), nullable=True))
    op.create_index("ix_decks_erase_at", "decks", ["erase_at"])


def downgrade() -> None:
    # The previous version would show what was deleted as if it were not.
    delete_rows(op.get_bind(), "decks", "erase_at IS NOT NULL")
    op.drop_index("ix_decks_erase_at", "decks")
    op.drop_column("decks", "kept")
    op.drop_column("decks", "erase_at")
