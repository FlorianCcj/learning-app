"""Exams and what they are about. Only adds: the previous version of the app ignores them."""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "exams",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("exam_on", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_exams_user_id_users", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_exams"),
    )
    op.create_index("ix_exams_user_id", "exams", ["user_id"])
    op.create_table(
        "exam_targets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("exam_id", sa.Uuid(), nullable=False),
        sa.Column("deck_id", sa.Uuid(), nullable=True),
        sa.Column("label_id", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "(deck_id IS NULL) <> (label_id IS NULL)", name="ck_exam_targets_one_object"
        ),
        sa.ForeignKeyConstraint(
            ["exam_id"], ["exams.id"], name="fk_exam_targets_exam_id_exams", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["deck_id"], ["decks.id"], name="fk_exam_targets_deck_id_decks", ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["label_id"], ["labels.id"], name="fk_exam_targets_label_id_labels", ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_exam_targets"),
    )
    op.create_index("ix_exam_targets_exam_id", "exam_targets", ["exam_id"])
    op.create_index("ix_exam_targets_deck_id", "exam_targets", ["deck_id"])
    op.create_index("ix_exam_targets_label_id", "exam_targets", ["label_id"])


def downgrade() -> None:
    op.drop_table("exam_targets")
    op.drop_table("exams")
