"""Who changed a card, how many times it changed, and cards deleted a moment ago. Only adds:
the previous version would show again a card deleted during the few seconds of an undo."""

import sqlalchemy as sa
from alembic import op

from learning_app_api.store.cascade import delete_rows

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("cards", sa.Column("version", sa.Integer(), nullable=False, server_default="1"))
    op.add_column("cards", sa.Column("deleted_at", sa.DateTime(), nullable=True))
    op.create_index("ix_cards_deleted_at", "cards", ["deleted_at"])
    op.create_table(
        "card_deletions",
        sa.Column("card_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["card_id"], ["cards.id"], name="fk_card_deletions_card_id_cards", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_card_deletions_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("card_id", name="pk_card_deletions"),
    )
    op.create_table(
        "card_editors",
        sa.Column("card_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["card_id"], ["cards.id"], name="fk_card_editors_card_id_cards", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_card_editors_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("card_id", "user_id", name="pk_card_editors"),
    )
    op.create_index("ix_card_editors_user_id", "card_editors", ["user_id"])


def downgrade() -> None:
    op.drop_table("card_editors")
    op.drop_table("card_deletions")
    delete_rows(op.get_bind(), "cards", "deleted_at IS NOT NULL")
    op.drop_index("ix_cards_deleted_at", "cards")
    for name in ("deleted_at", "version"):
        op.drop_column("cards", name)
