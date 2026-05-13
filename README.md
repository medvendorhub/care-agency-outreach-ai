# 🤖 CarePulse AI: Autonomous Care Agency Outreach Agent

> A "Cyber-Industrial" AI lead generation and outreach system designed to automate the B2B sales funnel for UK Care Agencies.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![AI](https://img.shields.io/badge/LLM-Llama--3.1-orange.svg)
![Platform](https://img.shields.io/badge/Deployment-Railway.app-green.svg)

## 🚀 The Vision
CarePulse AI is not just a scraper—it's a fully autonomous sales representative. It navigates the UK care market, identifies high-value agencies via Google Maps, crawls their websites for contact intelligence, and uses **Llama-3.1 (Groq)** to draft hyper-personalized, high-conversion outreach emails.

## 🛠️ Technical Architecture

### 1. Data Intelligence (The Scraper)
- **Engine**: Google Maps API + BeautifulSoup4.
- **Capabilities**: Extracts provider names, ratings, addresses, and crawls websites to bypass the "missing email" bottleneck common in care sector data.

### 2. Cognitive Engine (The AI)
- **Model**: `Llama-3.1-8b-instant` via Groq.
- **Strategy**: Uses "Contextual Injection" to generate emails based on the specific services offered by the agency (e.g., Domiciliary Care, Dementia Support).

### 3. Command Center (The Dashboard)
- **Stack**: Streamlit (Cyber-Industrial Design System).
- **Features**: Real-time lead tracking, response rate analytics, and "Manual Override" for approving AI-generated drafts.

### 4. Autonomous Infrastructure
- **Internal Scheduler**: A custom background thread architecture that allows 24/7 operation on cloud platforms like Railway without needing external cron services.
- **Persistence**: PostgreSQL backend with SQLAlchemy ORM for scalable lead management.

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/medvendorhub/care-agency-outreach-ai.git
   cd care-agency-outreach-agent
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables:**
   Create a `.env` file with:
   - `GROQ_API_KEY`: For AI generation.
   - `GOOGLE_MAPS_API_KEY`: For lead discovery.
   - `GMAIL_APP_PASSWORD`: For outreach delivery.
   - `DATABASE_URL`: PostgreSQL or SQLite.

4. **Launch the Command Center:**
   ```bash
   streamlit run dashboard/app.py
   ```

## ☁️ Cloud Deployment
Optimized for **Railway.app** with a "single-service" architecture. The dashboard and the autonomous worker run in parallel to stay within free-tier resource limits while maintaining 100% uptime.

## 📈 Portfolio Impact
This project demonstrates expertise in:
- **Autonomous Agent Design**
- **LLM Integration & Prompt Engineering**
- **Cloud Infrastructure & PostgreSQL**
- **Full-stack Python (Streamlit/SQLAlchemy)**

---
Developed with ❤️ for the UK Care Sector.
