from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON
from .base import Base
import datetime

class CareAgency(Base):
    __tablename__ = "care_agencies"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(String, unique=True, index=True) # CQC Provider ID
    name = Column(String, index=True)
    address = Column(String)
    phone = Column(String)
    email = Column(String, unique=True, index=True)
    website = Column(String)
    cqc_rating = Column(String) # Outstanding, Good, etc.
    service_type = Column(String) # Home care, Nursing home, etc.
    location_data = Column(JSON) # Store raw Google Maps/CQC data
    
    status = Column(String, default="New") # New, Contacted, Replied, Booked, Opted Out
    last_contacted = Column(DateTime, nullable=True)
    calls_booked = Column(Integer, default=0)
    is_paused = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    def __repr__(self):
        return f"<CareAgency(name='{self.name}', email='{self.email}', status='{self.status}')>"
