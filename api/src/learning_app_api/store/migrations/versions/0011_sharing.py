"""Rights given to others, and what each person chose to review. Only adds: the previous
version of the app goes on with the creator of each object."""

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def _to(name: str, table: str, *, owner: str, ondelete: str = "CASCADE") -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(
        [name], [f"{table}.id"], name=f"fk_{owner}_{name}_{table}", ondelete=ondelete
    )


def upgrade() -> None:
    op.create_table(
        "grants",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid()),
        sa.Column("group_id", sa.Uuid()),
        sa.Column("deck_id", sa.Uuid()),
        sa.Column("card_id", sa.Uuid()),
        sa.Column("label_id", sa.Uuid()),
        sa.Column("right", sa.Integer(), nullable=False),
        sa.Column("granted_by", sa.Uuid()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        _to("user_id", "users", owner="grants"),
        _to("group_id", "labels", owner="grants"),
        _to("deck_id", "decks", owner="grants"),
        _to("card_id", "cards", owner="grants"),
        _to("label_id", "labels", owner="grants"),
        _to("granted_by", "users", owner="grants", ondelete="SET NULL"),
        sa.CheckConstraint("(user_id IS NULL) <> (group_id IS NULL)", name="ck_grants_one_subject"),
        sa.CheckConstraint(
            "(deck_id IS NOT NULL) + (card_id IS NOT NULL) + (label_id IS NOT NULL) = 1",
            name="ck_grants_one_object",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_grants"),
        *(
            sa.UniqueConstraint(subject, target, name=f"uq_grants_{subject}_{target}")
            for subject in ("user_id", "group_id")
            for target in ("deck_id", "card_id", "label_id")
        ),
    )
    for name in ("deck_id", "card_id", "label_id", "granted_by"):
        op.create_index(f"ix_grants_{name}", "grants", [name])
    op.create_table(
        "invitations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("deck_id", sa.Uuid()),
        sa.Column("card_id", sa.Uuid()),
        sa.Column("label_id", sa.Uuid()),
        sa.Column("right", sa.Integer(), nullable=False),
        sa.Column("invited_by", sa.Uuid()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        _to("deck_id", "decks", owner="invitations"),
        _to("card_id", "cards", owner="invitations"),
        _to("label_id", "labels", owner="invitations"),
        _to("invited_by", "users", owner="invitations", ondelete="SET NULL"),
        sa.CheckConstraint(
            "(deck_id IS NOT NULL) + (card_id IS NOT NULL) + (label_id IS NOT NULL) = 1",
            name="ck_invitations_one_object",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_invitations"),
    )
    for name in ("email", "deck_id", "card_id", "label_id", "invited_by", "expires_at"):
        op.create_index(f"ix_invitations_{name}", "invitations", [name])
    op.create_table(
        "review_sources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("deck_id", sa.Uuid()),
        sa.Column("label_id", sa.Uuid()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        _to("user_id", "users", owner="review_sources"),
        _to("deck_id", "decks", owner="review_sources"),
        _to("label_id", "labels", owner="review_sources"),
        sa.CheckConstraint(
            "(deck_id IS NULL) <> (label_id IS NULL)", name="ck_review_sources_one_object"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_review_sources"),
        sa.UniqueConstraint("user_id", "deck_id", name="uq_review_sources_user_id_deck_id"),
        sa.UniqueConstraint("user_id", "label_id", name="uq_review_sources_user_id_label_id"),
    )
    for name in ("deck_id", "label_id"):
        op.create_index(f"ix_review_sources_{name}", "review_sources", [name])
    op.create_table(
        "review_exclusions",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("deck_id", sa.Uuid(), nullable=False),
        _to("user_id", "users", owner="review_exclusions"),
        _to("deck_id", "decks", owner="review_exclusions"),
        sa.PrimaryKeyConstraint("user_id", "deck_id", name="pk_review_exclusions"),
    )
    op.create_index("ix_review_exclusions_deck_id", "review_exclusions", ["deck_id"])


def downgrade() -> None:
    for table in ("review_exclusions", "review_sources", "invitations", "grants"):
        op.drop_table(table)
