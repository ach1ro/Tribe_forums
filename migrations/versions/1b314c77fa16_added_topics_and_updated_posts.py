"""added topics and updated posts

Revision ID: 1b314c77fa16
Revises: bb9a46e1078c
Create Date: 2026-03-14 17:35:10.335633

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1b314c77fa16'
down_revision: Union[str, Sequence[str], None] = 'bb9a46e1078c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
