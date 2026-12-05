"""create entity

Revision ID: 21b65fed6ab3
Revises: 5d75aef2f46c
Create Date: 2026-11-29 16:05:03.326329

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '21b65fed6ab3'
down_revision: Union[str, Sequence[str], None] = '5d75aef2f46c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
