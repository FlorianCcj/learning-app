"""Reading links: who opened which one. Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "reading_links",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("fingerprint", sa.String(), nullable=False),
        sa.Column("deck_id", sa.Uuid(), nullable=True),
        sa.Column("label_id", sa.Uuid(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("max_uses", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "(deck_id IS NULL) <> (label_id IS NULL)", name="ck_reading_links_one_object"
        ),
        sa.ForeignKeyConstraint(
            ["deck_id"], ["decks.id"], name="fk_reading_links_deck_id_decks", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["label_id"], ["labels.id"], name="fk_reading_links_label_id_labels", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            name="fk_reading_links_created_by_users",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_reading_links"),
        sa.UniqueConstraint("fingerprint", name="uq_reading_links_fingerprint"),
    )
    for column in ("deck_id", "label_id", "created_by", "expires_at"):
        op.create_index(f"ix_reading_links_{column}", "reading_links", [column])
    op.create_table(
        "reading_link_uses",
        sa.Column("link_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["link_id"],
            ["reading_links.id"],
            name="fk_reading_link_uses_link_id_reading_links",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_reading_link_uses_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("link_id", "user_id", name="pk_reading_link_uses"),
    )
    op.create_index("ix_reading_link_uses_user_id", "reading_link_uses", ["user_id"])


def downgrade() -> None:
    op.drop_table("reading_link_uses")
    op.drop_table("reading_links")
