"""Preserve existing code attempts and add evidence for systems/design activities."""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"


def upgrade():
    op.add_column("attempts", sa.Column("response", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("attempts", "response")
