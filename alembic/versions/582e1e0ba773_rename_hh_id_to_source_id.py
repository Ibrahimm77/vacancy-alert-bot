"""rename hh_id to source_id

Revision ID: 582e1e0ba773
Revises: a834bf712309
Create Date: 2026-12-27 20:53:51.836823

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '582e1e0ba773'
down_revision: Union[str, Sequence[str], None] = 'a834bf712309'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("vacancies", "hh_id", new_column_name="source_id")
    op.execute("ALTER INDEX ix_vacancies_hh_id RENAME TO ix_vacancies_source_id")


def downgrade() -> None:
    op.execute("ALTER INDEX ix_vacancies_source_id RENAME TO ix_vacancies_hh_id")
    op.alter_column("vacancies", "source_id", new_column_name="hh_id")
