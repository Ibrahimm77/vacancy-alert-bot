"""Track Telegram delivery."""
from alembic import op
import sqlalchemy as sa

revision = "a834bf712309"
down_revision = "9cfd2b37825f"


def upgrade():
    op.add_column("vacancies", sa.Column("sent", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.alter_column("vacancies", "sent", server_default=sa.false())


def downgrade():
    op.drop_column("vacancies", "sent")
