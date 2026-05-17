"""leads workspace_id nullable for anonymous landing page captures

Revision ID: c1a4f9e2d830
Revises: b3810ac4c8f9
Create Date: 2026-05-15

"""
from alembic import op
import sqlalchemy as sa

revision = "c1a4f9e2d830"
down_revision = "b3810ac4c8f9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "leads", "workspace_id",
        existing_type=sa.dialects.postgresql.UUID(as_uuid=True),
        nullable=True,
    )


def downgrade() -> None:
    # Null rows will block this — clear them first if needed
    op.alter_column(
        "leads", "workspace_id",
        existing_type=sa.dialects.postgresql.UUID(as_uuid=True),
        nullable=False,
    )
