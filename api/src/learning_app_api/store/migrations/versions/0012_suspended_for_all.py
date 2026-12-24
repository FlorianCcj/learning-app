"""Cards set aside for everyone. Only adds: the previous version keeps offering them."""

import sqlalchemy as sa
from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "shared_suspensions",
        sa.Column("card_id", sa.Uuid(), nullable=False),
        sa.Column("suspended_by", sa.Uuid()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["card_id"],
            ["cards.id"],
            name="fk_shared_suspensions_card_id_cards",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["suspended_by"],
            ["users.id"],
            name="fk_shared_suspensions_suspended_by_users",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("card_id", name="pk_shared_suspensions"),
    )


def downgrade() -> None:
    op.drop_table("shared_suspensions")
