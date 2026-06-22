from sqlalchemy import Column, String, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base, TimestampMixin, GUID


class Workspace(Base, TimestampMixin):
    """One workspace per business/client."""
    __tablename__ = "workspaces"

    name = Column(String(255), nullable=False)
    owner_email = Column(String(255), nullable=False)
    plan = Column(String(50), default="starter")  # starter | pro | agency
    credits_remaining = Column(String(10), default="50")
    is_active = Column(Boolean, default=True)
    subscription_status = Column(String(50), default="trialing")  # trialing | active | past_due | cancelled
    stripe_customer_id = Column(String(255), nullable=True)
    stripe_subscription_id = Column(String(255), nullable=True)
    stripe_price_id = Column(String(255), nullable=True)

    brand_kits = relationship("BrandKit", back_populates="workspace", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="workspace", cascade="all, delete-orphan")


class BrandKit(Base, TimestampMixin):
    """Extracted brand identity — heart of Vibiz-style flow."""
    __tablename__ = "brand_kits"

    workspace_id = Column(GUID(), ForeignKey("workspaces.id"), nullable=False)
    source_url = Column(String(2048))
    source_description = Column(String(2000))

    name = Column(String(255))
    tagline = Column(String(500))
    description = Column(String(2000))
    industry = Column(String(100))
    value_proposition = Column(String(1000))

    # stored as JSON blobs
    target_audience = Column(JSON, default=dict)
    brand_voice = Column(JSON, default=dict)
    colors = Column(JSON, default=dict)
    products_services = Column(JSON, default=list)
    social_proof = Column(JSON, default=list)
    unique_differentiators = Column(JSON, default=list)
    platforms_priority = Column(JSON, default=list)

    cta_primary = Column(String(200))
    cta_secondary = Column(String(200))
    stripe_ready = Column(Boolean, default=False)

    workspace = relationship("Workspace", back_populates="brand_kits")
    projects = relationship("Project", back_populates="brand_kit")


class Project(Base, TimestampMixin):
    """One campaign run — brand + creatives + campaigns + schedule."""
    __tablename__ = "projects"

    workspace_id = Column(GUID(), ForeignKey("workspaces.id"), nullable=False)
    brand_kit_id = Column(GUID(), ForeignKey("brand_kits.id"))
    name = Column(String(255), nullable=False)
    status = Column(String(50), default="draft")  # draft | generating | live | paused | complete
    budget_usd = Column(String(20), default="500")
    landing_page_html = Column(String)  # full generated HTML
    landing_page_url = Column(String(2048))

    workspace = relationship("Workspace", back_populates="projects")
    brand_kit = relationship("BrandKit", back_populates="projects")
    campaigns = relationship("Campaign", back_populates="project", cascade="all, delete-orphan")
    scheduled_posts = relationship("ScheduledPost", back_populates="project", cascade="all, delete-orphan")
