"""Handing over the role of creator (D-67). Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0023"
down_revision = "0022"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "transfers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("target_kind", sa.String(), nullable=False),
        sa.Column("target_id", sa.Uuid(), nullable=False),
        sa.Column("candidate_id", sa.Uuid(), nullable=True),
        sa.Column("answer_by", sa.DateTime(), nullable=True),
        sa.Column("suggested_id", sa.Uuid(), nullable=True),
        sa.Column("suggested_at", sa.DateTime(), nullable=True),
        sa.Column("tried", sa.JSON(), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["candidate_id"],
            ["users.id"],
            name="fk_transfers_candidate_id_users",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["suggested_id"],
            ["users.id"],
            name="fk_transfers_suggested_id_users",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_transfers"),
        sa.UniqueConstraint("target_kind", "target_id", name="uq_transfers_target_kind_target_id"),
    )
    for column in ("candidate_id", "answer_by", "suggested_at"):
        op.create_index(f"ix_transfers_{column}", "transfers", [column])


def downgrade() -> None:
    op.drop_table("transfers")
