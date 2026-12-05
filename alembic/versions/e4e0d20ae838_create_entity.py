"""create entity

Revision ID: e4e0d20ae838
Revises: 36f9c72b9624
Create Date: 2026-11-29 15:23:17.512861

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e4e0d20ae838'
down_revision: Union[str, Sequence[str], None] = '36f9c72b9624'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
