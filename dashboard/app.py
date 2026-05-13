import os
import sys

# Fix pathing for cloud deployment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from models.base import SessionLocal
from models.agency import CareAgency
from models.outreach import OutreachLog
from sqlalchemy import func
import logging
import threading
from agent.scheduler import start_forever # Our internal scheduler
import random

# --- CONFIGURATION ---
st.set_page_config(
    page_title="AI Outreach Commander",
    page_icon="📡",
    layout="wide",
)

# Startup Health-Check
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("🚀 Streamlit Dashboard starting...")

# --- CUSTOM STYLING (INTER & SPECIFIC HEX CODES) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

    /* Global Overrides */
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }

    .main {
        background-color: #0f1117;
        color: #e4e6eb;
    }

    /* Card Surface */
    .st-emotion-cache-12w0qpk, .st-emotion-cache-1r6slb0, .card-surface {
        background-color: #1e2130 !important;
        border: 1px solid #2d313f;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }

    /* Status Badges */
    .badge {
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        display: inline-block;
    }
    .badge-grey { background-color: #4b4e5c; color: #d1d2d9; }
    .badge-blue { background-color: #2563eb; color: white; }
    .badge-yellow { background-color: #d97706; color: white; }
    .badge-green { background-color: #059669; color: white; }
    .badge-red { background-color: #dc2626; color: white; }

    /* Top Bar Styling */
    .top-bar-container {
        background-color: #1e2130;
        padding: 15px 25px;
        border-radius: 10px;
        margin-bottom: 25px;
        border-bottom: 2px solid #2563eb;
    }

    /* Run Button CTA */
    .stButton > button {
        width: 100%;
        border-radius: 8px;
        background-color: #2563eb;
        color: white;
        font-weight: 700;
        border: none;
        padding: 10px;
    }
    .stButton > button:hover {
        background-color: #1d4ed8;
        border: none;
    }

    /* Sidebar Logo Placeholder */
    .logo-placeholder {
        height: 80px;
        width: 80px;
        background: linear-gradient(135deg, #2563eb 0%, #059669 100%);
        border-radius: 16px;
        margin: 0 auto 20px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        color: white;
        font-weight: 800;
    }
    </style>
""", unsafe_allow_html=True)

# --- BACKGROUND AGENT ---
@st.cache_resource
def launch_agent():
    logger.info("🧵 Launching Background Outreach Agent thread...")
    thread = threading.Thread(target=start_forever, daemon=True)
    thread.start()
    return True

# Initialize background agent
launch_agent()

# --- THEME & UI ---
if 'leads_df' not in st.session_state:
    st.session_state.leads_df = pd.DataFrame([
        {"id": 1, "Agency": "Healthy Hearts Care", "Region": "London", "Rating": "Outstanding", "Status": "New", "Calls": 0},
        {"id": 2, "Agency": "Silver Birch Home", "Region": "Manchester", "Rating": "Good", "Status": "Contacted", "Calls": 0},
        {"id": 3, "Agency": "Bluebell Nursing", "Region": "Birmingham", "Rating": "Good", "Status": "Replied", "Calls": 1},
        {"id": 4, "Agency": "Lakeside Assisted", "Region": "Bristol", "Rating": "Outstanding", "Status": "Booked", "Calls": 1},
        {"id": 5, "Agency": "Oakwood Manor", "Region": "London", "Rating": "Requires Improvement", "Status": "Opted Out", "Calls": 0},
    ])

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("<div class='logo-placeholder'>CP</div>", unsafe_allow_html=True)
    st.title("CarePulse AI")
    st.markdown("---")
    
    st.subheader("Controls")
    if st.button("🚀 RUN AGENT NOW", key="run_agent"):
        st.toast("Agent sequence initiated...")
        
    st.markdown("---")
    st.subheader("Filters")
    f_status = st.selectbox("By Status", ["All"] + list(st.session_state.leads_df["Status"].unique()))
    f_region = st.selectbox("By Region", ["All"] + list(st.session_state.leads_df["Region"].unique()))
    
    st.markdown("---")
    st.caption("v1.2.0 | Connected to PostgreSQL")

# --- TOP STATUS BAR ---
with st.container():
    st.markdown("<div class='top-bar-container'>", unsafe_allow_html=True)
    t1, t2, t3, t4 = st.columns([1, 1.5, 1.5, 1.5])
    
    with t1:
        st.markdown("<div style='font-size: 12px; color: #9ca3af;'>AGENT STATUS</div>", unsafe_allow_html=True)
        st.markdown("<div style='color: #059669; font-weight: 700;'>● RUNNING</div>", unsafe_allow_html=True)
    
    with t2:
        st.markdown("<div style='font-size: 12px; color: #9ca3af;'>LAST RUN</div>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight: 600;'>Today, 09:45 AM</div>", unsafe_allow_html=True)
        
    with t3:
        st.markdown("<div style='font-size: 12px; color: #9ca3af;'>NEXT SCHEDULED</div>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight: 600;'>Tomorrow, 09:00 AM</div>", unsafe_allow_html=True)
        
    with t4:
        st.markdown("<div style='font-size: 12px; color: #9ca3af;'>TOTAL UPTIME</div>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight: 600;'>14 Days, 2 Hours</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

# --- DASHBOARD CONTENT ---
st.title("Outreach Command Center")

# Filter logic
filtered_df = st.session_state.leads_df.copy()
if f_status != "All":
    filtered_df = filtered_df[filtered_df["Status"] == f_status]
if f_region != "All":
    filtered_df = filtered_df[filtered_df["Region"] == f_region]

# Metrics Row
m1, m2, m3 = st.columns(3)
m1.metric("Active Leads", len(filtered_df))
m2.metric("Pending Follow-ups", "14")
m3.metric("Response Rate", "24%")

st.markdown("### Lead Pipelines")

# Table with custom styling
def get_badge(status):
    colors = {
        "New": "grey",
        "Contacted": "blue",
        "Replied": "yellow",
        "Booked": "green",
        "Opted Out": "red"
    }
    color = colors.get(status, "grey")
    return f"<span class='badge badge-{color}'>{status}</span>"

# Mobile Responsive Table (using columns)
for _, row in filtered_df.iterrows():
    with st.container():
        st.markdown("<div class='card-surface'>", unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
        c1.markdown(f"**{row['Agency']}**<br><span style='font-size: 12px; color: #9ca3af;'>{row['Region']}</span>", unsafe_allow_html=True)
        c2.markdown(f"Rating: **{row['Rating']}**", unsafe_allow_html=True)
        c3.markdown(get_badge(row['Status']), unsafe_allow_html=True)
        with c4:
            if st.button("Details", key=f"det_{row['id']}"):
                st.info(f"Viewing {row['Agency']}")
        st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.caption("AI Outreach Agent Dashboard | Secure SSL Encrypted")
