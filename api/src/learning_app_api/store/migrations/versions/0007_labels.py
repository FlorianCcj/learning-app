"""Labels on decks and cards, and the public tags prepared for a deck. Only adds: the previous
version of the app ignores these tables."""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "labels",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(), nullable=False),
        sa.Column("creator_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["creator_id"], ["users.id"], name="fk_labels_creator_id_users"),
        sa.PrimaryKeyConstraint("id", name="pk_labels"),
    )
    op.create_index("ix_labels_creator_id", "labels", ["creator_id"])
    op.create_table(
        "label_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("label_id", sa.Uuid(), nullable=False),
        sa.Column("deck_id", sa.Uuid(), nullable=True),
        sa.Column("card_id", sa.Uuid(), nullable=True),
        sa.Column("added_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "(deck_id IS NULL) <> (card_id IS NULL)", name="ck_label_items_one_object"
        ),
        sa.ForeignKeyConstraint(
            ["label_id"], ["labels.id"], name="fk_label_items_label_id_labels", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["deck_id"], ["decks.id"], name="fk_label_items_deck_id_decks", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["card_id"], ["cards.id"], name="fk_label_items_card_id_cards", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["added_by"], ["users.id"], name="fk_label_items_added_by_users", ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_label_items"),
        sa.UniqueConstraint("label_id", "deck_id", name="uq_label_items_label_id_deck_id"),
        sa.UniqueConstraint("label_id", "card_id", name="uq_label_items_label_id_card_id"),
    )
    op.create_index("ix_label_items_deck_id", "label_items", ["deck_id"])
    op.create_index("ix_label_items_card_id", "label_items", ["card_id"])
    op.create_table(
        "public_tags",
        sa.Column("deck_id", sa.Uuid(), nullable=False),
        sa.Column("key", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["deck_id"], ["decks.id"], name="fk_public_tags_deck_id_decks", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("deck_id", "key", name="pk_public_tags"),
    )
    op.create_index("ix_public_tags_key", "public_tags", ["key"])


def downgrade() -> None:
    op.drop_table("public_tags")
    op.drop_table("label_items")
    op.drop_table("labels")
