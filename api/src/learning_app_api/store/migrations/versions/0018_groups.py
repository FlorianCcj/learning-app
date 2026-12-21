"""Groups: who is a member, who moderates, who was invited. Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def _key(table: str, column: str, target: str, ondelete: str = "CASCADE"):
    return sa.ForeignKeyConstraint(
        [column], [f"{target}.id"], name=f"fk_{table}_{column}_{target}", ondelete=ondelete
    )


def upgrade() -> None:
    op.create_table(
        "memberships",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("moderator", sa.Boolean(), nullable=False),
        sa.Column("show_name", sa.Boolean(), nullable=False),
        sa.Column("joined_at", sa.DateTime(), nullable=False),
        _key("memberships", "group_id", "labels"),
        _key("memberships", "user_id", "users"),
        sa.PrimaryKeyConstraint("id", name="pk_memberships"),
        sa.UniqueConstraint("group_id", "user_id", name="uq_memberships_group_id_user_id"),
    )
    op.create_index("ix_memberships_user_id", "memberships", ["user_id"])
    op.create_table(
        "group_invitations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("invited_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("declined_at", sa.DateTime(), nullable=True),
        sa.CheckConstraint(
            "(user_id IS NULL) <> (email IS NULL)", name="ck_group_invitations_one_person"
        ),
        _key("group_invitations", "group_id", "labels"),
        _key("group_invitations", "user_id", "users"),
        _key("group_invitations", "invited_by", "users", "SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_group_invitations"),
    )
    for column in ("group_id", "user_id", "email", "invited_by", "expires_at"):
        op.create_index(f"ix_group_invitations_{column}", "group_invitations", [column])


def downgrade() -> None:
    op.drop_table("group_invitations")
    op.drop_table("memberships")
