"""Store merged phone practice without changing existing progress or attempts."""
from alembic import op
import sqlalchemy as sa

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('pocket_practice', sa.Column('id', sa.Integer(), primary_key=True),
                    sa.Column('payload', sa.JSON(), nullable=False))


def downgrade():
    op.drop_table('pocket_practice')
