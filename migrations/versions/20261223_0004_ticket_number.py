"""sequential ticket_number for display ids

Revision ID: 20261223_0004
Revises: 20261222_0003
Create Date: 2026-12-23 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261223_0004"
down_revision: Union[str, None] = "20261222_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("tickets", sa.Column("ticket_number", sa.Integer(), nullable=True))
    op.execute(
        """
        WITH ordered AS (
            SELECT id, (ROW_NUMBER() OVER (ORDER BY created_at, id) + 1000)::INTEGER AS n
            FROM tickets
        )
        UPDATE tickets t
        SET ticket_number = ordered.n
        FROM ordered
        WHERE t.id = ordered.id
        """
    )
    op.execute(
        """
        CREATE SEQUENCE IF NOT EXISTS tickets_ticket_number_seq;
        SELECT setval(
            'tickets_ticket_number_seq',
            GREATEST(COALESCE((SELECT MAX(ticket_number) FROM tickets), 1000), 1000)
        );
        """
    )
    op.alter_column("tickets", "ticket_number", nullable=False)
    op.execute(
        "ALTER TABLE tickets ALTER COLUMN ticket_number SET DEFAULT nextval('tickets_ticket_number_seq')"
    )
    op.create_index(op.f("ix_tickets_ticket_number"), "tickets", ["ticket_number"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_tickets_ticket_number"), table_name="tickets")
    op.drop_column("tickets", "ticket_number")
    op.execute("DROP SEQUENCE IF EXISTS tickets_ticket_number_seq")
