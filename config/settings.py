import os
import httpx
import logging
from pydantic import Field, validator, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Settings(BaseSettings):
    # AI Config (Using Groq as affordable alternative to OpenAI)
    GROQ_API_KEY: SecretStr
    GROQ_MODEL: str = "llama-3.1-8b-instant"
    
    # Core API Keys
    SENDGRID_API_KEY: SecretStr
    GOOGLE_MAPS_API_KEY: SecretStr
    CALENDLY_API_KEY: SecretStr
    
    # Email Credentials
    GMAIL_USER: str
    GMAIL_APP_PASSWORD: SecretStr
    
    # Paths & URLs
    GOOGLE_CALENDAR_CREDENTIALS_PATH: str = "config/google_credentials.json"
    DATABASE_URL: str
    REDIS_URL: str
    
    # App Settings
    DEBUG: bool = False
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def validate_all_keys(self):
        """Health-check to ensure all API keys are live before startup."""
        logger.info("🚀 Running startup health-check...")
        errors = []

        # 1. Groq Check
        try:
            with httpx.Client() as client:
                resp = client.get(
                    "https://api.groq.com/openai/v1/models",
                    headers={"Authorization": f"Bearer {self.GROQ_API_KEY.get_secret_value()}"},
                    timeout=5.0
                )
                if resp.status_code != 200:
                    errors.append(f"Groq Key Invalid (HTTP {resp.status_code})")
        except Exception as e:
            errors.append(f"Groq Check Failed: {str(e)}")

        # 2. SendGrid Check
        try:
            with httpx.Client() as client:
                resp = client.get(
                    "https://api.sendgrid.com/v3/scopes",
                    headers={"Authorization": f"Bearer {self.SENDGRID_API_KEY.get_secret_value()}"},
                    timeout=5.0
                )
                if resp.status_code != 200:
                    errors.append(f"SendGrid Key Invalid (HTTP {resp.status_code})")
        except Exception as e:
            errors.append(f"SendGrid Check Failed: {str(e)}")

        # 3. Google Maps Check
        try:
            with httpx.Client() as client:
                resp = client.get(
                    f"https://maps.googleapis.com/maps/api/place/textsearch/json?query=test&key={self.GOOGLE_MAPS_API_KEY.get_secret_value()}",
                    timeout=5.0
                )
                data = resp.json()
                if data.get("status") == "REQUEST_DENIED":
                    errors.append(f"Google Maps Key Invalid: {data.get('error_message')}")
        except Exception as e:
            errors.append(f"Google Maps Check Failed: {str(e)}")

        if errors:
            error_msg = "\n".join([f"❌ {err}" for err in errors])
            raise ValueError(f"Credential Validation Failed:\n{error_msg}")
        
        logger.info("✅ All credentials validated. System ready.")

try:
    settings = Settings()
except Exception as e:
    logger.error(f"Configuration Error: {e}")
    settings = None
