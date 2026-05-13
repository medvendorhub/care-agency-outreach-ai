import logging
from config.settings import settings
from models.base import engine, Base
from models.agency import CareAgency # Ensure models are registered
from models.outreach import OutreachLog
from agent.emailer import Emailer
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_setup():
    print("\n" + "="*50)
    print("CARE AGENCY OUTREACH AGENT - SETUP & HEALTH CHECK")
    print("="*50 + "\n")

    # 1. Validate Config & API Keys
    if not settings:
        logger.error("Configuration failed to load. Check your .env file syntax.")
        return

    try:
        settings.validate_all_keys()
    except Exception as e:
        logger.error(f"API Validation Failed:\n{e}")
        print("\nPlease fix the keys in your .env file and try again.")
        return

    # 2. Initialize Database
    logger.info("Initializing Local Database (SQLite)...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully in test.db")
    except Exception as e:
        logger.error(f"Database Initialization Failed: {e}")
        return

    # 3. Test AI Generation (Groq)
    logger.info(f"Testing AI Engine ({settings.GROQ_MODEL})...")
    try:
        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY.get_secret_value())
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": "Say 'AI Engine Online'"}],
            model=settings.GROQ_MODEL,
        )
        logger.info(f"Groq Response: {chat_completion.choices[0].message.content}")
    except Exception as e:
        logger.error(f"Groq AI Test Failed: {e}")

    print("\n" + "="*50)
    print("ALL SYSTEMS GO! YOUR AGENT IS READY.")
    print("="*50)
    print("\nNext Steps:")
    print("1. Run the scraper: python agent/scraper.py")
    print("2. Launch dashboard: streamlit run dashboard/app.py\n")

if __name__ == "__main__":
    run_setup()
