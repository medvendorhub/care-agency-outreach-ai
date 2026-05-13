import logging
from agent.orchestrator import OutreachOrchestrator
from config.settings import settings
import sys

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_bulk_campaign(auto_send=False):
    orchestrator = OutreachOrchestrator()
    leads = orchestrator.get_uncontacted_leads(limit=10)
    
    if not leads:
        if not auto_send:
            print("\n--- No new leads found. Run the scraper first! ---")
        return

    if auto_send:
        logger.info(f"🤖 AUTO-PILOT: Starting outreach for {len(leads)} leads...")
    else:
        print(f"\n🚀 Starting Outreach Campaign ({len(leads)} leads found)")
        print("="*50)

    for lead in leads:
        print(f"\n📍 AGENCY: {lead.name}")
        print(f"📍 LOCATION: {lead.address}")
        
        email = lead.email
        if not email:
            print("⚠️  MISSING EMAIL: This lead has no email in the database.")
            email = input("👉 Enter email manually (or hit Enter to skip): ").strip()
            if not email:
                print("Skipping lead...")
                continue
            lead.email = email # Update lead object temporarily

        print("\n🧠 Generating AI Draft...")
        try:
            draft = orchestrator.ai.generate_outreach_email(lead.name, lead.address)
            print("-" * 30)
            print(draft)
            print("-" * 30)
            
            if auto_send:
                choice = 'y'
            else:
                choice = input(f"\n📩 SEND this email to {email}? (y/n/skip): ").lower().strip()
            
            if choice == 'y':
                print("Sending...")
                # Split content into Subject and Body
                lines = draft.split("\n")
                subject = lines[0].replace("Subject: ", "").strip()
                body = "\n".join(lines[1:]).strip()
                
                success = orchestrator.emailer.send_outreach(email, subject, body)
                if success:
                    orchestrator.log_email_sent(lead.id, draft)
                    print(f"✅ SUCCESS: Email sent to {lead.name}")
                else:
                    print(f"❌ FAILED: Could not send to {lead.name}")
            else:
                print("Skipping this lead.")
                
        except Exception as e:
            print(f"❌ Error during generation: {e}")

    print("\n" + "="*50)
    print("🎉 CAMPAIGN COMPLETE!")
    print("Check your dashboard to see updated statuses.")

if __name__ == "__main__":
    is_auto = "--auto" in sys.argv
    run_bulk_campaign(auto_send=is_auto)
