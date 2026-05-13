from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .base import Base
import datetime
import enum

class LeadStatus(enum.Enum):
    NEW = "New"
    CONTACTED = "Contacted"
    REPLIED = "Replied"
    BOOKED = "Booked"
    OPTED_OUT = "Opted Out"

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    agency_name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    address = Column(String)
    region = Column(String)
    cqc_rating = Column(String)
    service_type = Column(String)
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    sequences = relationship("EmailSequence", back_populates="lead")
    calendar_events = relationship("CalendarEvent", back_populates="lead")

class EmailSequence(Base):
    __tablename__ = "email_sequences"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    sequence_step = Column(Integer) # 1, 2, 3
    scheduled_at = Column(DateTime)
    sent_at = Column(DateTime, nullable=True)
    subject = Column(String)
    body = Column(String)
    opened = Column(Boolean, default=False)
    clicked = Column(Boolean, default=False)

    lead = relationship("Lead", back_populates="sequences")

class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    event_id = Column(String) # External ID from Google/Outlook
    booked_at = Column(DateTime, default=datetime.datetime.utcnow)
    meeting_time = Column(DateTime)
    platform = Column(String) # Google Meet, Zoom, etc.

    lead = relationship("Lead", back_populates="calendar_events")

class OptOut(Base):
    __tablename__ = "opt_outs"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    opted_out_at = Column(DateTime, default=datetime.datetime.utcnow)
    reason = Column(String, nullable=True)
