"""Create lesson evidence and progress tables."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None


def upgrade():
    op.create_table("progress", sa.Column("lesson_id", sa.String(60), primary_key=True),
        sa.Column("completed_at", sa.DateTime, nullable=False), sa.Column("reviewed_at", sa.DateTime),
        sa.Column("due_at", sa.DateTime, nullable=False), sa.Column("assisted", sa.Boolean, nullable=False),
        sa.Column("xp", sa.Integer, nullable=False), sa.Column("review_count", sa.Integer, nullable=False))
    op.create_table("attempts", sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("lesson_id", sa.String(60), nullable=False), sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("local_day", sa.String(10), nullable=False), sa.Column("passed", sa.Boolean, nullable=False),
        sa.Column("assisted", sa.Boolean, nullable=False), sa.Column("code", sa.Text, nullable=False))
    op.create_index("ix_attempts_lesson_id", "attempts", ["lesson_id"])
    op.create_index("ix_attempts_local_day", "attempts", ["local_day"])


def downgrade():
    op.drop_table("attempts")
    op.drop_table("progress")
