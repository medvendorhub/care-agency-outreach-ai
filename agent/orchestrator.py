from sqlalchemy.orm import Session
from models.base import SessionLocal
from models.agency import CareAgency
from models.outreach import OutreachLog
from datetime import datetime
from agent.ai_engine import AIEngine
from agent.emailer import Emailer
import logging

logger = logging.getLogger(__name__)

class OutreachOrchestrator:
    def __init__(self):
        logger.info("Initializing OutreachOrchestrator...")
        try:
            self.db: Session = SessionLocal()
            logger.info("✅ Database connection established.")
        except Exception as e:
            logger.error(f"❌ Database connection failed: {e}")
            raise
        self.ai = AIEngine()
        self.emailer = Emailer()
        logger.info("🚀 OutreachOrchestrator service started successfully.")

    def send_ai_outreach(self, agency_id: int):
        """Orchestrate AI generation and email sending for a single lead."""
        lead = self.db.query(CareAgency).filter(CareAgency.id == agency_id).first()
        if not lead or not lead.email:
            logger.warning(f"Cannot send outreach to lead {agency_id} - Lead not found or missing email.")
            return False

        logger.info(f"Generating AI email for {lead.name}...")
        email_content = self.ai.generate_outreach_email(lead.name, lead.address)
        
        # Split content into Subject and Body (Groq usually returns both)
        lines = email_content.split("\n")
        subject = lines[0].replace("Subject: ", "").strip()
        body = "\n".join(lines[1:]).strip()

        logger.info(f"Sending email to {lead.email}...")
        success = self.emailer.send_outreach(lead.email, subject, body)
        
        if success:
            self.log_email_sent(agency_id, email_content)
            return True
        return False

    def get_uncontacted_leads(self, limit=100):
        """Fetch leads that have never been contacted and are not paused."""
        return self.db.query(CareAgency).filter(
            CareAgency.status == "New",
            CareAgency.is_paused == False
        ).limit(limit).all()

    def update_lead_status(self, agency_id: int, status: str):
        """Update the outreach status of a lead."""
        lead = self.db.query(CareAgency).filter(CareAgency.id == agency_id).first()
        if lead:
            lead.status = status
            self.db.commit()
            logger.info(f"Updated lead {agency_id} status to {status}")
        return lead

    def log_email_sent(self, agency_id: int, content: str):
        """Record an email outreach event."""
        lead = self.db.query(CareAgency).filter(CareAgency.id == agency_id).first()
        if lead:
            lead.status = "Contacted"
            lead.last_contacted = datetime.utcnow()
            
            log = OutreachLog(
                agency_id=agency_id,
                contact_method="email",
                content=content,
                status="sent"
            )
            self.db.add(log)
            self.db.commit()
            logger.info(f"Logged email sent to {lead.name}")

    def mark_replied(self, agency_id: int):
        """Mark a lead as having replied."""
        return self.update_lead_status(agency_id, "Replied")

    def mark_booked(self, agency_id: int):
        """Mark a lead as having a call booked."""
        lead = self.db.query(CareAgency).filter(CareAgency.id == agency_id).first()
        if lead:
            lead.status = "Booked"
            lead.calls_booked += 1
            self.db.commit()
            logger.info(f"Marked lead {agency_id} as Booked")
        return lead

    def add_lead(self, lead_data: dict):
        """Add or update a lead with deduplication by provider_id."""
        p_id = lead_data.get('provider_id')
        if not p_id:
            logger.warning(f"Skipping lead {lead_data.get('name')} - No provider_id.")
            return None
            
        existing = self.db.query(CareAgency).filter(CareAgency.provider_id == p_id).first()
        if existing:
            # Update existing if needed (e.g., CQC rating change)
            for key, value in lead_data.items():
                if value is not None:
                    setattr(existing, key, value)
            self.db.commit()
            return existing
        else:
            new_lead = CareAgency(**lead_data)
            self.db.add(new_lead)
            self.db.commit()
            return new_lead

    def __del__(self):
        self.db.close()
