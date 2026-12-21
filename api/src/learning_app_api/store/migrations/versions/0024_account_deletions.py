"""Deleting an account in two steps (D-80), and successions that follow (D-67). Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0024"
down_revision = "0023"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "account_deletions",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("asked_at", sa.DateTime(), nullable=False),
        sa.Column("erase_at", sa.DateTime(), nullable=False),
        sa.Column("designated", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_account_deletions_user_id_users",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name="pk_account_deletions"),
    )
    op.create_index("ix_account_deletions_erase_at", "account_deletions", ["erase_at"])
    with op.batch_alter_table("transfers") as batch:
        batch.add_column(
            sa.Column("succession", sa.Boolean(), nullable=False, server_default=sa.false())
        )


def downgrade() -> None:
    with op.batch_alter_table("transfers") as batch:
        batch.drop_column("succession")
    op.drop_table("account_deletions")
