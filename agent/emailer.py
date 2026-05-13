import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config.settings import settings
import logging

logger = logging.getLogger(__name__)

class Emailer:
    def __init__(self):
        self.sender = settings.GMAIL_USER
        logger.info(f"Emailer initialized with {self.sender}")

    def send_outreach(self, to_email: str, subject: str, body: str):
        """Sends an email using Gmail SMTP (No domain required)."""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))

            # Connect to Gmail SMTP
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(
                    settings.GMAIL_USER, 
                    settings.GMAIL_APP_PASSWORD.get_secret_value()
                )
                server.send_message(msg)
            
            logger.info(f"✅ Email sent successfully to {to_email}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send email to {to_email}: {e}")
            return False

def send_outreach_email(to_email: str, subject: str, content: str):
    """Legacy function for backwards compatibility."""
    emailer = Emailer()
    return emailer.send_outreach(to_email, subject, content)
