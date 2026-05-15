from sqlalchemy import Column, String, JSON, Float, Text
from sqlalchemy.dialects.postgresql import UUID
from models.base import Base, TimestampMixin


class Job(Base, TimestampMixin):
    """Tracks every autonomous agent run — persists across restarts."""
    __tablename__ = "jobs"

    owner_email = Column(String(255), nullable=False, index=True)
    workspace_id = Column(String(255), nullable=True)
    status = Column(String(50), default="running")  # running | complete | failed | retrying
    current_step = Column(String(100), default="brand_extract")
    completed_steps = Column(JSON, default=list)
    retry_count = Column(String(10), default="0")
    errors = Column(JSON, default=list)

    # inputs
    url = Column(String(2048), default="")
    description = Column(Text, default="")
    budget_usd = Column(Float, default=500)
    platforms = Column(JSON, default=list)

    # outputs
    brand_kit = Column(JSON, default=dict)
    creatives = Column(JSON, default=dict)
    landing_page = Column(JSON, default=dict)
    campaigns = Column(JSON, default=dict)
    schedule = Column(JSON, default=dict)
