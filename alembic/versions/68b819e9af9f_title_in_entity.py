"""title in entity

Revision ID: 68b819e9af9f
Revises: 5208b2b59580
Create Date: 2026-12-18 17:47:39.581016

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '68b819e9af9f'
down_revision: Union[str, Sequence[str], None] = '5208b2b59580'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass