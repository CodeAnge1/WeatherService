"""roles migration

Revision ID: b9dc6c6e6bb1
Revises: be6121954b5a
Create Date: 2026-12-16 21:44:51.153226

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b9dc6c6e6bb1'
down_revision: Union[str, Sequence[str], None] = 'be6121954b5a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

all_table_names = (
    "countries",
    "regions",
    "station_statuses",
    "weather_stations",
    "sensor_types",
    "sensors",
    "measurement_units",
    "measurement_parameters",
    "measurements",
    "external_id_types",
    "external_ids",
)

meteorologist_tables = (
    "sensors",
    "measurements",
)


def upgrade() -> None:
    """Upgrade schema."""

    op.execute("CREATE ROLE admin NOLOGIN")
    op.execute("CREATE ROLE meteorologist NOLOGIN")
    op.execute("CREATE ROLE analyst NOLOGIN")

    for table in all_table_names:
        op.execute(
            f"GRANT SELECT ON public.{table} "
            "TO admin, meteorologist, analyst"
        )

        op.execute(
            f"GRANT INSERT, UPDATE, DELETE ON public.{table} "
            "TO admin"
        )

        op.execute(
            f"GRANT USAGE ON SEQUENCE public.{table}_id_seq "
            "TO admin"
        )

    for table in meteorologist_tables:
        op.execute(
            f"GRANT INSERT, UPDATE ON public.{table} "
            "TO meteorologist"
        )

        op.execute(
            f"GRANT USAGE ON SEQUENCE public.{table}_id_seq "
            "TO meteorologist"
        )


def downgrade() -> None:
    """Downgrade schema."""

    for table in meteorologist_tables:
        op.execute(
            f"REVOKE USAGE ON SEQUENCE public.{table}_id_seq "
            "FROM meteorologist"
        )

        op.execute(
            f"REVOKE INSERT, UPDATE ON public.{table} "
            "FROM meteorologist"
        )

    for table in all_table_names:
        op.execute(
            f"REVOKE USAGE ON SEQUENCE public.{table}_id_seq "
            "FROM admin"
        )

        op.execute(
            f"REVOKE INSERT, UPDATE, DELETE ON public.{table} "
            "FROM admin"
        )

        op.execute(
            f"REVOKE SELECT ON public.{table} "
            "FROM admin, meteorologist, analyst"
        )

    op.execute("DROP ROLE admin")
    op.execute("DROP ROLE meteorologist")
    op.execute("DROP ROLE analyst")