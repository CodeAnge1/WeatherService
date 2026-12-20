"""grant user management to admin

Revision ID: 0f7103417f62
Revises: b9dc6c6e6bb1
Create Date: 2026-12-20 16:02:06.243102

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0f7103417f62'
down_revision: Union[str, Sequence[str], None] = 'b9dc6c6e6bb1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.execute("ALTER ROLE admin CREATEROLE")

    op.execute("GRANT meteorologist TO admin WITH ADMIN OPTION, INHERIT FALSE, SET FALSE")
    op.execute("GRANT analyst TO admin WITH ADMIN OPTION, INHERIT FALSE, SET FALSE")


def downgrade() -> None:
    """Downgrade schema."""

    op.execute("REVOKE analyst FROM admin")
    op.execute("REVOKE meteorologist FROM admin")

    op.execute("ALTER ROLE admin NOCREATEROLE")
