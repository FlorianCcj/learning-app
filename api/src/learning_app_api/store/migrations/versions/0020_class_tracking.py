"""Class tracking: who declared teaching a group, and who stopped sharing their progress.
Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def _key(table: str, column: str, target: str):
    return sa.ForeignKeyConstraint(
        [column], [f"{target}.id"], name=f"fk_{table}_{column}_{target}", ondelete="CASCADE"
    )


def upgrade() -> None:
    for table, column in (("group_teachers", "declared_at"), ("progress_stops", "stopped_at")):
        op.create_table(
            table,
            sa.Column("group_id", sa.Uuid(), nullable=False),
            sa.Column("user_id", sa.Uuid(), nullable=False),
            sa.Column(column, sa.DateTime(), nullable=False),
            _key(table, "group_id", "labels"),
            _key(table, "user_id", "users"),
            sa.PrimaryKeyConstraint("group_id", "user_id", name=f"pk_{table}"),
        )
        op.create_index(f"ix_{table}_user_id", table, ["user_id"])


def downgrade() -> None:
    op.drop_table("progress_stops")
    op.drop_table("group_teachers")
