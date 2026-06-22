"""add outbound audit engine tables

Revision ID: b7d9f2c5e441
Revises: a91c2b4d7e66
Create Date: 2026-06-22

"""
from alembic import op
import sqlalchemy as sa


revision = "b7d9f2c5e441"
down_revision = "a91c2b4d7e66"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "prospects",
        sa.Column("workspace_id", sa.UUID(), nullable=False),
        sa.Column("business_name", sa.String(length=255), nullable=False),
        sa.Column("website_url", sa.String(length=2048), nullable=False),
        sa.Column("industry", sa.String(length=100), nullable=True),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("contact_name", sa.String(length=255), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=50), nullable=True),
        sa.Column("source", sa.String(length=100), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_prospects_workspace_id"), "prospects", ["workspace_id"], unique=False)
    op.create_index(op.f("ix_prospects_status"), "prospects", ["status"], unique=False)

    op.create_table(
        "audit_reports",
        sa.Column("prospect_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("report_type", sa.String(length=100), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("content", sa.JSON(), nullable=True),
        sa.Column("file_path", sa.String(length=2048), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["prospect_id"], ["prospects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_audit_reports_prospect_id"), "audit_reports", ["prospect_id"], unique=False)

    op.create_table(
        "outreach_drafts",
        sa.Column("prospect_id", sa.UUID(), nullable=False),
        sa.Column("channel", sa.String(length=50), nullable=True),
        sa.Column("subject", sa.String(length=255), nullable=True),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("sequence_step", sa.String(length=50), nullable=True),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["prospect_id"], ["prospects.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_outreach_drafts_prospect_id"), "outreach_drafts", ["prospect_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_outreach_drafts_prospect_id"), table_name="outreach_drafts")
    op.drop_table("outreach_drafts")
    op.drop_index(op.f("ix_audit_reports_prospect_id"), table_name="audit_reports")
    op.drop_table("audit_reports")
    op.drop_index(op.f("ix_prospects_status"), table_name="prospects")
    op.drop_index(op.f("ix_prospects_workspace_id"), table_name="prospects")
    op.drop_table("prospects")
