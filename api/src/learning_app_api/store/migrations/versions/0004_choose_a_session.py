"""Cards set aside, and how many new cards a person learns at a time. Only adds: the previous
version of the app ignores the table, and the column can stay empty."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "card_suspensions",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("card_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_card_suspensions_user_id_users", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["card_id"], ["cards.id"], name="fk_card_suspensions_card_id_cards", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("user_id", "card_id", name="pk_card_suspensions"),
    )
    op.create_index("ix_card_suspensions_card_id", "card_suspensions", ["card_id"])
    op.add_column("users", sa.Column("new_cards_per_session", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "new_cards_per_session")
    op.drop_table("card_suspensions")
