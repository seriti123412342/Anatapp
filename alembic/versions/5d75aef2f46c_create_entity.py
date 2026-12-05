"""create entity

Revision ID: 5d75aef2f46c
Revises: e4e0d20ae838
Create Date: 2026-11-29 15:44:34.455931

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5d75aef2f46c'
down_revision: Union[str, Sequence[str], None] = 'e4e0d20ae838'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
