from sqlalchemy import Column, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import relationship

from models.base import Base, GUID, TimestampMixin


class Prospect(Base, TimestampMixin):
    __tablename__ = "prospects"

    workspace_id = Column(GUID(), ForeignKey("workspaces.id"), nullable=False, index=True)
    business_name = Column(String(255), nullable=False)
    website_url = Column(String(2048), nullable=False)
    industry = Column(String(100), default="local business")
    location = Column(String(255), default="")
    contact_name = Column(String(255), default="")
    email = Column(String(255), default="")
    phone = Column(String(50), default="")
    source = Column(String(100), default="manual")
    status = Column(String(50), default="identified", index=True)
    score = Column(Float, default=0)
    notes = Column(Text, default="")

    audits = relationship("AuditReport", back_populates="prospect", cascade="all, delete-orphan")
    outreach_drafts = relationship("OutreachDraft", back_populates="prospect", cascade="all, delete-orphan")


class AuditReport(Base, TimestampMixin):
    __tablename__ = "audit_reports"

    prospect_id = Column(GUID(), ForeignKey("prospects.id"), nullable=False, index=True)
    status = Column(String(50), default="generated")
    report_type = Column(String(100), default="growth_audit")
    title = Column(String(255), nullable=False)
    content = Column(JSON, default=dict)
    file_path = Column(String(2048), nullable=True)

    prospect = relationship("Prospect", back_populates="audits")


class OutreachDraft(Base, TimestampMixin):
    __tablename__ = "outreach_drafts"

    prospect_id = Column(GUID(), ForeignKey("prospects.id"), nullable=False, index=True)
    channel = Column(String(50), default="email")
    subject = Column(String(255), default="")
    body = Column(Text, nullable=False)
    status = Column(String(50), default="draft")
    sequence_step = Column(String(50), default="initial")

    prospect = relationship("Prospect", back_populates="outreach_drafts")
