"""added topics and updated posts

Revision ID: bb9a46e1078c
Revises: 3a901c7e743b
Create Date: 2026-03-13 15:00:59.900842

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bb9a46e1078c'
down_revision: Union[str, Sequence[str], None] = '3a901c7e743b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
