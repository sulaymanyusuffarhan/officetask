"""Add daily desk-entered media output tracking.

Revision ID: d8e9f0a1b2c3
Revises: c7d8e9f0a1b2
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "d8e9f0a1b2c3"
down_revision: Union[str, None] = "c7d8e9f0a1b2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "media_output_entries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("work_date", sa.Date(), nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("entered_by_id", sa.Integer(), nullable=False),
        sa.Column("programme_name", sa.String(length=160), nullable=False),
        sa.Column("episodes_count", sa.Integer(), nullable=False),
        sa.Column("live_count", sa.Integer(), nullable=False),
        sa.Column("story_count", sa.Integer(), nullable=False),
        sa.Column("client_production_count", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["employee_id"], ["users.id"], name=op.f("fk_media_output_entries_employee_id_users")),
        sa.ForeignKeyConstraint(["entered_by_id"], ["users.id"], name=op.f("fk_media_output_entries_entered_by_id_users")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_media_output_entries")),
        sa.CheckConstraint("episodes_count >= 0 AND live_count >= 0 AND story_count >= 0 AND client_production_count >= 0",
                           name="ck_media_output_nonnegative_counts"),
    )
    for column in ("work_date", "employee_id", "entered_by_id"):
        op.create_index(f"ix_media_output_entries_{column}", "media_output_entries", [column], unique=False)


def downgrade() -> None:
    for column in ("entered_by_id", "employee_id", "work_date"):
        op.drop_index(f"ix_media_output_entries_{column}", table_name="media_output_entries")
    op.drop_table("media_output_entries")
