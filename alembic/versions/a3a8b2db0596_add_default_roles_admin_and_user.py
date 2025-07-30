"""Add default roles admin and user

Revision ID: a3a8b2db0596
Revises: 2ce5688a2995
Create Date: 2025-07-30 10:58:13.363698

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a3a8b2db0596'
down_revision: Union[str, Sequence[str], None] = '2ce5688a2995'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("INSERT INTO roles (name) VALUES ('admin'), ('user')")


def downgrade() -> None:
    """Downgrade schema."""
    pass
