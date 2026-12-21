"""A report keeps who created its deck: once the deck is gone, they still never see it (D-73,
D-151, #33). Only adds a column that may be empty: the previous version ignores it."""

import sqlalchemy as sa
from alembic import op

revision = "0025"
down_revision = "0024"
branch_labels = None
depends_on = None

KEY = "fk_reports_deck_creator_id_users"


def upgrade() -> None:
    with op.batch_alter_table("reports") as batch:
        batch.add_column(sa.Column("deck_creator_id", sa.Uuid(), nullable=True))
        batch.create_foreign_key(KEY, "users", ["deck_creator_id"], ["id"], ondelete="SET NULL")
    op.execute(
        "UPDATE reports SET deck_creator_id ="
        " (SELECT creator_id FROM decks WHERE decks.id = reports.deck_id)"
    )


def downgrade() -> None:
    with op.batch_alter_table("reports") as batch:
        batch.drop_constraint(KEY, type_="foreignkey")
        batch.drop_column("deck_creator_id")
