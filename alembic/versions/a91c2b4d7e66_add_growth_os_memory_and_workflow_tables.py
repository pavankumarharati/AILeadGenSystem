"""add growth os memory and workflow tables

Revision ID: a91c2b4d7e66
Revises: f2a8c1e0b9d4
Create Date: 2026-06-22

"""
from alembic import op
import sqlalchemy as sa


revision = "a91c2b4d7e66"
down_revision = "f2a8c1e0b9d4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "growth_memory_facts",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("fact_type", sa.String(length=100), nullable=False),
        sa.Column("source", sa.String(length=100), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("content", sa.JSON(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_growth_memory_facts_client_id"), "growth_memory_facts", ["client_id"], unique=False)

    op.create_table(
        "scheduled_growth_actions",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("action_type", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("schedule", sa.String(length=100), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_scheduled_growth_actions_client_id"), "scheduled_growth_actions", ["client_id"], unique=False)

    op.create_table(
        "growth_integration_events",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_growth_integration_events_client_id"), "growth_integration_events", ["client_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_growth_integration_events_client_id"), table_name="growth_integration_events")
    op.drop_table("growth_integration_events")
    op.drop_index(op.f("ix_scheduled_growth_actions_client_id"), table_name="scheduled_growth_actions")
    op.drop_table("scheduled_growth_actions")
    op.drop_index(op.f("ix_growth_memory_facts_client_id"), table_name="growth_memory_facts")
    op.drop_table("growth_memory_facts")
