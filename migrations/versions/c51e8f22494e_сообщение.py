"""сообщение

Revision ID: c51e8f22494e
Revises: 8177999ba093
Create Date: 2026-03-13 14:07:34.051691

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c51e8f22494e'
down_revision: Union[str, Sequence[str], None] = '8177999ba093'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
