"""add index

Revision ID: 059280d62402
Revises: e24083138208
Create Date: 2026-12-28 04:52:38.827654

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '059280d62402'
down_revision: Union[str, Sequence[str], None] = 'e24083138208'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(
        "ix_measurements_parameter_date", "measurements",
        ["parameter_id", "measured_at", "station_id", "value"]
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_measurements_parameter_date", "measurements")
