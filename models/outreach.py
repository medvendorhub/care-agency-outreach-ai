from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base
import datetime

class OutreachLog(Base):
    __tablename__ = "outreach_logs"

    id = Column(Integer, primary_key=True, index=True)
    agency_id = Column(Integer, ForeignKey("care_agencies.id"))
    contact_method = Column(String)  # email, call, etc.
    content = Column(String)
    status = Column(String)  # sent, failed, replied
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    agency = relationship("CareAgency")

    def __repr__(self):
        return f"<OutreachLog(agency_id={self.agency_id}, method='{self.contact_method}')>"
