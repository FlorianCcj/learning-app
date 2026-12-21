"""Public decks, and the time those who added one keep it once it is private again. Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "deck_publications",
        sa.Column("deck_id", sa.Uuid(), nullable=False),
        sa.Column("published_at", sa.DateTime(), nullable=False),
        sa.Column("published_by", sa.Uuid(), nullable=True),
        sa.Column("language", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["deck_id"],
            ["decks.id"],
            name="fk_deck_publications_deck_id_decks",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["published_by"],
            ["users.id"],
            name="fk_deck_publications_published_by_users",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("deck_id", name="pk_deck_publications"),
    )
    op.create_index("ix_deck_publications_published_by", "deck_publications", ["published_by"])
    op.create_table(
        "deck_private_graces",
        sa.Column("deck_id", sa.Uuid(), nullable=False),
        sa.Column("until", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["deck_id"],
            ["decks.id"],
            name="fk_deck_private_graces_deck_id_decks",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("deck_id", name="pk_deck_private_graces"),
    )
    op.create_index("ix_deck_private_graces_until", "deck_private_graces", ["until"])


def downgrade() -> None:
    op.drop_table("deck_private_graces")
    op.drop_table("deck_publications")
