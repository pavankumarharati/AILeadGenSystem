"""add growth os tables

Revision ID: f2a8c1e0b9d4
Revises: d4f0e8b8c6a1
Create Date: 2026-06-21

"""
from alembic import op
import sqlalchemy as sa


revision = "f2a8c1e0b9d4"
down_revision = "d4f0e8b8c6a1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "clients",
        sa.Column("workspace_id", sa.UUID(), nullable=False),
        sa.Column("website_url", sa.String(length=2048), nullable=False),
        sa.Column("business_name", sa.String(length=255), nullable=False),
        sa.Column("industry", sa.String(length=100), nullable=True),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("audience", sa.String(length=1000), nullable=True),
        sa.Column("tone", sa.String(length=100), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_clients_workspace_id"), "clients", ["workspace_id"], unique=False)

    op.create_table(
        "growth_agents",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("focus", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("output_summary", sa.String(length=1000), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_growth_agents_client_id"), "growth_agents", ["client_id"], unique=False)

    op.create_table(
        "growth_assets",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("asset_type", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("file_path", sa.String(length=2048), nullable=True),
        sa.Column("content", sa.JSON(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_growth_assets_client_id"), "growth_assets", ["client_id"], unique=False)

    op.create_table(
        "analytics_signals",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("traffic", sa.Float(), nullable=True),
        sa.Column("leads", sa.Float(), nullable=True),
        sa.Column("impressions", sa.Float(), nullable=True),
        sa.Column("ctr", sa.Float(), nullable=True),
        sa.Column("cpa", sa.Float(), nullable=True),
        sa.Column("rankings", sa.JSON(), nullable=True),
        sa.Column("voice_opportunities", sa.JSON(), nullable=True),
        sa.Column("video_opportunities", sa.JSON(), nullable=True),
        sa.Column("diagnosis", sa.Text(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_analytics_signals_client_id"), "analytics_signals", ["client_id"], unique=False)

    op.create_table(
        "daily_reports",
        sa.Column("client_id", sa.UUID(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("wins", sa.JSON(), nullable=True),
        sa.Column("risks", sa.JSON(), nullable=True),
        sa.Column("recommendations", sa.JSON(), nullable=True),
        sa.Column("next_actions", sa.JSON(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["clients.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_daily_reports_client_id"), "daily_reports", ["client_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_daily_reports_client_id"), table_name="daily_reports")
    op.drop_table("daily_reports")
    op.drop_index(op.f("ix_analytics_signals_client_id"), table_name="analytics_signals")
    op.drop_table("analytics_signals")
    op.drop_index(op.f("ix_growth_assets_client_id"), table_name="growth_assets")
    op.drop_table("growth_assets")
    op.drop_index(op.f("ix_growth_agents_client_id"), table_name="growth_agents")
    op.drop_table("growth_agents")
    op.drop_index(op.f("ix_clients_workspace_id"), table_name="clients")
    op.drop_table("clients")
