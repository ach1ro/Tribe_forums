"""сообщение

Revision ID: 8177999ba093
Revises: 454c45c81ca0
Create Date: 2026-03-03 19:05:36.836420

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8177999ba093'
down_revision: Union[str, Sequence[str], None] = '454c45c81ca0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
