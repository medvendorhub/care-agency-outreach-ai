import requests
import time
import logging
import os
import re
from bs4 import BeautifulSoup
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CareAgencyScraper:
    def __init__(self):
        self.cqc_base_url = "https://api.cqc.org.uk/public/v1"
        self.google_maps_key = os.getenv("GOOGLE_MAPS_API_KEY")
        self.rate_limit_delay = 0.5 # 500ms between requests

    def _rate_limit(self):
        time.sleep(self.rate_limit_delay)

    def fetch_cqc_providers(self, page=1, per_page=100) -> List[Dict]:
        """Fetch provider list from CQC API."""
        url = f"{self.cqc_base_url}/providers"
        params = {"page": page, "perPage": per_page}
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json"
        }
        try:
            response = requests.get(url, params=params, headers=headers)
            response.raise_for_status()
            data = response.json()
            return data.get("providers", [])
        except Exception as e:
            logger.error(f"Error fetching CQC providers: {e}")
            return []

    def get_cqc_provider_details(self, provider_id: str) -> Dict:
        """Fetch detailed info for a single provider, including rating."""
        url = f"{self.cqc_base_url}/providers/{provider_id}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json"
        }
        try:
            self._rate_limit()
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching details for provider {provider_id}: {e}")
            return {}

    def search_google_places(self, query: str) -> Dict:
        """Search for an agency on Google Maps to get website/phone/email."""
        if not self.google_maps_key:
            logger.warning("Google Maps API Key not set.")
            return {}

        url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        params = {
            "query": query,
            "key": self.google_maps_key
        }
        
        try:
            self._rate_limit()
            response = requests.get(url, params=params)
            data = response.json()
            if data["results"]:
                # Get more details for the first result
                place_id = data["results"][0]["place_id"]
                return self.get_google_place_details(place_id)
            return {}
        except Exception as e:
            logger.error(f"Error searching Google Places: {e}")
            return {}

    def get_google_place_details(self, place_id: str) -> Dict:
        """Fetch website and phone from Google Place Details API."""
        url = "https://maps.googleapis.com/maps/api/place/details/json"
        params = {
            "place_id": place_id,
            "fields": "name,formatted_address,formatted_phone_number,website",
            "key": self.google_maps_key
        }
        try:
            response = requests.get(url, params=params)
            return response.json().get("result", {})
        except Exception as e:
            logger.error(f"Error fetching Google place details: {e}")
            return {}

    def run_google_extraction(self, location="UK", limit=20):
        """Use Google Maps to find care agencies directly."""
        logger.info(f"Searching Google Maps for Care Agencies in {location}...")
        url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        params = {
            "query": f"Care Agency in {location}",
            "key": self.google_maps_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            results = data.get("results", [])[:limit]
            
            leads = []
            for res in results:
                place_id = res.get("place_id")
                details = self.get_google_place_details(place_id)
                website = details.get("website")
                email = None
                
                if website:
                    logger.info(f"Crawling website for email: {website}")
                    email = self._scrape_email_from_website(website)
                
                lead = {
                    "provider_id": place_id,
                    "name": res.get("name"),
                    "address": res.get("formatted_address"),
                    "phone": details.get("formatted_phone_number"),
                    "website": website,
                    "email": email,
                    "cqc_rating": "Pending Search",
                    "service_type": "Care Agency"
                }
                leads.append(lead)
                logger.info(f"Found on Google: {lead['name']} (Email: {email})")
            
            return leads
        except Exception as e:
            logger.error(f"Google extraction failed: {e}")
            return []

    def run_full_extraction(self, max_pages=1):
        """Legacy method redirected to Google Extraction."""
        return self.run_google_extraction(limit=10)

    def _scrape_email_from_website(self, url: str) -> str:
        """Visit website and try to find an email address."""
        if not url:
            return None
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Common email regex
            email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
            
            # 1. Look for mailto: links
            for a in soup.find_all('a', href=True):
                if "mailto:" in a['href']:
                    return a['href'].replace("mailto:", "").split("?")[0]
            
            # 2. Search entire text content
            emails = re.findall(email_pattern, response.text)
            if emails:
                # Filter out garbage
                valid_emails = [e for e in emails if not e.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg'))]
                if valid_emails:
                    return valid_emails[0]
            
            return None
        except Exception as e:
            logger.debug(f"Could not scrape email from {url}: {e}")
            return None

    def _extract_rating(self, details: Dict) -> str:
        # CQC API structure for ratings can vary
        latest_report = details.get("currentRatings", {}).get("overall", {})
        return latest_report.get("rating", "No Rating")

if __name__ == "__main__":
    from agent.orchestrator import OutreachOrchestrator
    
    print("Starting Care Agency Scraper...")
    scraper = CareAgencyScraper()
    orchestrator = OutreachOrchestrator()
    
    # Run a small scrape (1 page) to test
    leads = scraper.run_full_extraction(max_pages=1)
    
    print(f"Found {len(leads)} potential leads. Saving to database...")
    
    for lead_data in leads:
        orchestrator.add_lead(lead_data)
        
    print("Scrape complete. Check your Streamlit dashboard!")
