import schedule
import time
import logging
import subprocess
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_scraper():
    logger.info(f"⏰ Starting scheduled SCRAPER at {datetime.now()}")
    try:
        subprocess.run(["python", "-m", "agent.scraper"], check=True)
        logger.info("✅ Scheduled Scraper finished successfully.")
    except Exception as e:
        logger.error(f"❌ Scheduled Scraper failed: {e}")

def run_outreach():
    logger.info(f"⏰ Starting scheduled OUTREACH at {datetime.now()}")
    try:
        subprocess.run(["python", "-m", "agent.bulk_outreach", "--auto"], check=True)
        logger.info("✅ Scheduled Outreach finished successfully.")
    except Exception as e:
        logger.error(f"❌ Scheduled Outreach failed: {e}")

def start_forever():
    logger.info("🚀 Internal Scheduler Started (24/7 mode)")
    
    # Schedule Scraper at 08:00 AM daily
    schedule.every().day.at("08:00").do(run_scraper)
    
    # Schedule Outreach at 09:00 AM daily
    schedule.every().day.at("09:00").do(run_outreach)

    while True:
        schedule.run_pending()
        time.sleep(60) # Check every minute

if __name__ == "__main__":
    # For testing, you can uncomment this to run immediately
    # run_scraper() 
    start_forever()
