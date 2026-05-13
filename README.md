# Care Agency Outreach Agent

An automated system for scraping care agency data, managing outreach campaigns, and tracking results via a Streamlit dashboard.

## Features
- **Scraper**: Automated care agency data extraction using Playwright and BeautifulSoup4.
- **Emailer**: Personalized outreach via SendGrid.
- **Scheduler**: Automated tasks managed by Celery and APScheduler.
- **Dashboard**: Real-time monitoring and management with Streamlit.
- **Database**: Persistent storage with SQLAlchemy and PostgreSQL.

## Folder Structure
```
/agent       - Scraper, emailer, scheduler, and calendar integration
/models      - SQLAlchemy ORM models
/dashboard   - Streamlit application
/config      - Configuration and environment settings
/tests       - Unit and integration tests
```

## Setup Instructions

### 1. Prerequisites
- Python 3.10+
- PostgreSQL
- Redis (for Celery)

### 2. Installation
1. Clone the repository:
   ```bash
# Care Agency Outreach Agent 🚀

AI-powered lead generation and outreach system for UK Care Agencies.

## 🚀 Deployment (Railway.app)

### 1. Variables to set in Railway:
- `GROQ_API_KEY`: Your Groq API Key.
- `GOOGLE_MAPS_API_KEY`: Your Google Maps API Key.
- `GMAIL_USER`: Your Gmail address.
- `GMAIL_APP_PASSWORD`: 16-character Google App Password.
- `DATABASE_URL`: Provided automatically by Railway PostgreSQL plugin.

### 2. Cron Jobs (Automation):
Go to **New -> Cron Job** in Railway and add these:
- **Daily Scraper** (8am): `0 8 * * *` -> Command: `python -m agent.scraper`
- **Daily Outreach** (9am): `0 9 * * *` -> Command: `python -m agent.bulk_outreach` (Note: Use `--auto-send` if you want it fully automated).

## 🛠 Local Setup
1. `pip install -r requirements.txt`
2. `python setup_project.py`
3. `python -m agent.scraper`
4. `streamlit run dashboard/app.py`

### 3. Configuration
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Update the `.env` file with your credentials (API keys, database URL, etc.).

### 4. Running the Application
- **Dashboard**: `streamlit run dashboard/app.py`
- **Celery Worker**: `celery -A agent.scheduler worker --loglevel=info`
- **Scraper**: `python agent/scraper.py`

## License
MIT
