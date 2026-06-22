"""add workspace billing fields

Revision ID: d4f0e8b8c6a1
Revises: c1a4f9e2d830
Create Date: 2026-05-28

"""
from alembic import op
import sqlalchemy as sa


revision = "d4f0e8b8c6a1"
down_revision = "c1a4f9e2d830"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("workspaces", sa.Column("subscription_status", sa.String(length=50), nullable=True))
    op.add_column("workspaces", sa.Column("stripe_customer_id", sa.String(length=255), nullable=True))
    op.add_column("workspaces", sa.Column("stripe_subscription_id", sa.String(length=255), nullable=True))
    op.add_column("workspaces", sa.Column("stripe_price_id", sa.String(length=255), nullable=True))
    op.execute("UPDATE workspaces SET subscription_status = 'trialing' WHERE subscription_status IS NULL")


def downgrade() -> None:
    op.drop_column("workspaces", "stripe_price_id")
    op.drop_column("workspaces", "stripe_subscription_id")
    op.drop_column("workspaces", "stripe_customer_id")
    op.drop_column("workspaces", "subscription_status")
