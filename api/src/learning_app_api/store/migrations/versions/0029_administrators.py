"""The administrators, and the install codes already used (D-161, D-166). Only adds two tables: the
previous version ignores them."""

import sqlalchemy as sa
from alembic import op

revision = "0029"
down_revision = "0028"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "administrators",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_administrators_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("user_id", name="pk_administrators"),
    )
    op.create_table(
        "used_install_codes",
        sa.Column("fingerprint", sa.String(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("fingerprint", name="pk_used_install_codes"),
    )


def downgrade() -> None:
    op.drop_table("used_install_codes")
    op.drop_table("administrators")
