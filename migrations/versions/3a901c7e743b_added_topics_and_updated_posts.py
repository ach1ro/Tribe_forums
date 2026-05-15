"""added topics and updated posts

Revision ID: 3a901c7e743b
Revises: c51e8f22494e
Create Date: 2026-03-13 14:52:55.411146

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3a901c7e743b'
down_revision: Union[str, Sequence[str], None] = 'c51e8f22494e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
