"""Reports on public decks, their comments, and decks taken out of the catalog. Only adds."""

import sqlalchemy as sa
from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def _key(table: str, column: str, target: str, ondelete: str = "CASCADE"):
    return sa.ForeignKeyConstraint(
        [column], [f"{target}.id"], name=f"fk_{table}_{column}_{target}", ondelete=ondelete
    )


def upgrade() -> None:
    op.create_table(
        "reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("deck_id", sa.Uuid(), nullable=True),
        sa.Column("deck_name", sa.String(), nullable=False),
        sa.Column("reporter_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("text", sa.String(), nullable=False),
        sa.Column("state", sa.String(), nullable=False),
        sa.Column("decision", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("decided_at", sa.DateTime(), nullable=True),
        _key("reports", "deck_id", "decks", "SET NULL"),
        _key("reports", "reporter_id", "users"),
        sa.PrimaryKeyConstraint("id", name="pk_reports"),
    )
    for column in ("deck_id", "reporter_id", "state", "decided_at"):
        op.create_index(f"ix_reports_{column}", "reports", [column])
    op.create_table(
        "report_comments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("report_id", sa.Uuid(), nullable=False),
        sa.Column("by_admin", sa.Boolean(), nullable=False),
        sa.Column("text", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        _key("report_comments", "report_id", "reports"),
        sa.PrimaryKeyConstraint("id", name="pk_report_comments"),
    )
    op.create_index("ix_report_comments_report_id", "report_comments", ["report_id"])
    op.create_table(
        "catalog_removals",
        sa.Column("deck_id", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.String(), nullable=False),
        sa.Column("removed_at", sa.DateTime(), nullable=False),
        sa.Column("contest", sa.String(), nullable=True),
        sa.Column("contested_at", sa.DateTime(), nullable=True),
        sa.Column("republish_allowed", sa.Boolean(), nullable=False),
        _key("catalog_removals", "deck_id", "decks"),
        sa.PrimaryKeyConstraint("deck_id", name="pk_catalog_removals"),
    )


def downgrade() -> None:
    op.drop_table("catalog_removals")
    op.drop_table("report_comments")
    op.drop_table("reports")
