"""Links and codes to enter a group, and who used them. Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None


def _key(table: str, column: str, target: str, ondelete: str = "CASCADE"):
    return sa.ForeignKeyConstraint(
        [column], [f"{target}.id"], name=f"fk_{table}_{column}_{target}", ondelete=ondelete
    )


def upgrade() -> None:
    op.create_table(
        "group_links",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.Column("max_uses", sa.Integer(), nullable=True),
        sa.Column("needs_approval", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "expires_at IS NOT NULL OR max_uses IS NOT NULL", name="ck_group_links_limited"
        ),
        _key("group_links", "group_id", "labels"),
        _key("group_links", "created_by", "users", "SET NULL"),
        sa.PrimaryKeyConstraint("id", name="pk_group_links"),
        sa.UniqueConstraint("code", name="uq_group_links_code"),
    )
    for column in ("group_id", "created_by", "expires_at"):
        op.create_index(f"ix_group_links_{column}", "group_links", [column])
    op.create_table(
        "group_link_uses",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("link_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("show_name", sa.Boolean(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=False),
        sa.Column("waiting", sa.Boolean(), nullable=False),
        _key("group_link_uses", "link_id", "group_links"),
        _key("group_link_uses", "user_id", "users"),
        sa.PrimaryKeyConstraint("id", name="pk_group_link_uses"),
        sa.UniqueConstraint("link_id", "user_id", name="uq_group_link_uses_link_id_user_id"),
    )
    op.create_index("ix_group_link_uses_user_id", "group_link_uses", ["user_id"])


def downgrade() -> None:
    op.drop_table("group_link_uses")
    op.drop_table("group_links")
