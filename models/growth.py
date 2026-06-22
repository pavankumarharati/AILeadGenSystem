from sqlalchemy import Column, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import relationship

from models.base import Base, GUID, TimestampMixin


class Client(Base, TimestampMixin):
    __tablename__ = "clients"

    workspace_id = Column(GUID(), ForeignKey("workspaces.id"), nullable=False, index=True)
    website_url = Column(String(2048), nullable=False)
    business_name = Column(String(255), nullable=False)
    industry = Column(String(100), default="local services")
    location = Column(String(255), default="")
    audience = Column(String(1000), default="")
    tone = Column(String(100), default="trustworthy, local, expert")
    status = Column(String(50), default="intake")
    slug = Column(String(255), nullable=False)

    agents = relationship("GrowthAgent", back_populates="client", cascade="all, delete-orphan")
    assets = relationship("GrowthAsset", back_populates="client", cascade="all, delete-orphan")
    analytics_signals = relationship("AnalyticsSignal", back_populates="client", cascade="all, delete-orphan")
    daily_reports = relationship("DailyReport", back_populates="client", cascade="all, delete-orphan")
    memory_facts = relationship("GrowthMemoryFact", back_populates="client", cascade="all, delete-orphan")
    scheduled_actions = relationship("ScheduledGrowthAction", back_populates="client", cascade="all, delete-orphan")
    integration_events = relationship("GrowthIntegrationEvent", back_populates="client", cascade="all, delete-orphan")


class GrowthAgent(Base, TimestampMixin):
    __tablename__ = "growth_agents"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    focus = Column(String(255), nullable=False)
    status = Column(String(50), default="ready")
    output_summary = Column(String(1000), default="")

    client = relationship("Client", back_populates="agents")


class GrowthAsset(Base, TimestampMixin):
    __tablename__ = "growth_assets"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    asset_type = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    status = Column(String(50), default="generated")
    file_path = Column(String(2048), nullable=True)
    content = Column(JSON, default=dict)

    client = relationship("Client", back_populates="assets")


class AnalyticsSignal(Base, TimestampMixin):
    __tablename__ = "analytics_signals"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    traffic = Column(Float, default=0)
    leads = Column(Float, default=0)
    impressions = Column(Float, default=0)
    ctr = Column(Float, default=0)
    cpa = Column(Float, default=0)
    rankings = Column(JSON, default=dict)
    voice_opportunities = Column(JSON, default=list)
    video_opportunities = Column(JSON, default=list)
    diagnosis = Column(Text, default="")

    client = relationship("Client", back_populates="analytics_signals")


class DailyReport(Base, TimestampMixin):
    __tablename__ = "daily_reports"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    summary = Column(Text, nullable=False)
    wins = Column(JSON, default=list)
    risks = Column(JSON, default=list)
    recommendations = Column(JSON, default=list)
    next_actions = Column(JSON, default=list)

    client = relationship("Client", back_populates="daily_reports")


class GrowthMemoryFact(Base, TimestampMixin):
    __tablename__ = "growth_memory_facts"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    fact_type = Column(String(100), nullable=False)
    source = Column(String(100), default="system")
    confidence = Column(Float, default=1)
    content = Column(JSON, default=dict)

    client = relationship("Client", back_populates="memory_facts")


class ScheduledGrowthAction(Base, TimestampMixin):
    __tablename__ = "scheduled_growth_actions"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    action_type = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    status = Column(String(50), default="planned")
    schedule = Column(String(100), default="manual")
    payload = Column(JSON, default=dict)

    client = relationship("Client", back_populates="scheduled_actions")


class GrowthIntegrationEvent(Base, TimestampMixin):
    __tablename__ = "growth_integration_events"

    client_id = Column(GUID(), ForeignKey("clients.id"), nullable=False, index=True)
    provider = Column(String(100), nullable=False)
    event_type = Column(String(100), nullable=False)
    status = Column(String(50), default="received")
    payload = Column(JSON, default=dict)

    client = relationship("Client", back_populates="integration_events")
