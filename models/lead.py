from sqlalchemy import Column, String, JSON, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from models.base import Base, TimestampMixin


class Lead(Base, TimestampMixin):
    __tablename__ = "leads"

    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))

    # identity
    name = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    company = Column(String(255))
    job_title = Column(String(255))
    linkedin_url = Column(String(2048))
    website = Column(String(2048))

    # source tracking
    source = Column(String(100))        # organic|meta_ad|google_ad|tiktok_ad|linkedin_ad|outreach
    source_platform = Column(String(50))
    source_campaign_id = Column(String(255))
    utm_source = Column(String(255))
    utm_medium = Column(String(255))
    utm_campaign = Column(String(255))

    # qualification
    score = Column(Float, default=0.0)   # 0-100
    status = Column(String(50), default="new")  # new|qualified|contacted|mql|sql|customer|lost
    icp_fit = Column(String(20))        # high|medium|low

    # enrichment
    enrichment_data = Column(JSON, default=dict)
    notes = Column(String(5000))
