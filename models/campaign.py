from sqlalchemy import Column, String, JSON, Boolean, ForeignKey, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models.base import Base, TimestampMixin


class Campaign(Base, TimestampMixin):
    __tablename__ = "campaigns"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    platform = Column(String(50), nullable=False)  # meta|google|linkedin|tiktok|youtube
    name = Column(String(255))
    objective = Column(String(100))  # LEAD_GENERATION|CONVERSIONS|AWARENESS
    status = Column(String(50), default="draft")  # draft|active|paused|complete
    budget_daily_usd = Column(Float)
    duration_days = Column(String(10))
    external_id = Column(String(255))  # platform campaign ID after launch
    config = Column(JSON, default=dict)  # full platform config
    metrics = Column(JSON, default=dict)  # spend, impressions, clicks, leads

    project = relationship("Project", back_populates="campaigns")
    ad_sets = relationship("AdSet", back_populates="campaign", cascade="all, delete-orphan")


class AdSet(Base, TimestampMixin):
    __tablename__ = "ad_sets"

    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False)
    name = Column(String(255))
    status = Column(String(50), default="draft")
    targeting = Column(JSON, default=dict)
    bid_strategy = Column(String(100))
    external_id = Column(String(255))
    metrics = Column(JSON, default=dict)

    campaign = relationship("Campaign", back_populates="ad_sets")
    creatives = relationship("Creative", back_populates="ad_set", cascade="all, delete-orphan")


class Creative(Base, TimestampMixin):
    __tablename__ = "creatives"

    ad_set_id = Column(UUID(as_uuid=True), ForeignKey("ad_sets.id"))
    platform = Column(String(50))
    format = Column(String(100))  # single_image|carousel|video|ugc
    variant = Column(String(10))  # A|B
    headline = Column(String(500))
    body = Column(String(5000))
    cta = Column(String(200))
    visual_brief = Column(String(2000))
    asset_url = Column(String(2048))  # generated image/video URL
    status = Column(String(50), default="draft")
    metrics = Column(JSON, default=dict)  # CTR, CPC, conversions

    ad_set = relationship("AdSet", back_populates="creatives")


class ScheduledPost(Base, TimestampMixin):
    __tablename__ = "scheduled_posts"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    platform = Column(String(50), nullable=False)
    variant = Column(String(10))
    content = Column(JSON, nullable=False)  # full post content
    scheduled_at = Column(String(50))
    posted_at = Column(String(50))
    status = Column(String(50), default="scheduled")  # scheduled|posted|failed|cancelled
    external_post_id = Column(String(255))
    metrics = Column(JSON, default=dict)  # likes, comments, reach, impressions

    project = relationship("Project", back_populates="scheduled_posts")
