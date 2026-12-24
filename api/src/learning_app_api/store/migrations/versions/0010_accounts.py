"""Accounts, and how many requests came lately. Only adds: the previous version of the app
only knows guests and goes on with them."""

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None

PROFILE = ("google_id", "email", "pseudonym", "pseudonym_key", "first_name", "last_name")


def upgrade() -> None:
    for name in PROFILE:
        op.add_column("users", sa.Column(name, sa.String(), nullable=True))
    op.add_column("users", sa.Column("age_declared_at", sa.DateTime(), nullable=True))
    op.add_column("users", sa.Column("nearly_deleted_at", sa.DateTime(), nullable=True))
    op.create_index("ix_users_google_id", "users", ["google_id"], unique=True)
    op.create_index("ix_users_pseudonym_key", "users", ["pseudonym_key"], unique=True)
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_review_log_rated_at", "review_log", ["rated_at"])
    op.create_table(
        "request_counts",
        sa.Column("key", sa.String(), nullable=False),
        sa.Column("count", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("key", name="pk_request_counts"),
    )


def downgrade() -> None:
    op.drop_table("request_counts")
    op.drop_index("ix_review_log_rated_at", "review_log")
    for index in ("ix_users_email", "ix_users_pseudonym_key", "ix_users_google_id"):
        op.drop_index(index, "users")
    for name in (*PROFILE, "age_declared_at", "nearly_deleted_at"):
        op.drop_column("users", name)
