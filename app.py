import streamlit as st
import pandas as pd
import plotly.express as px

from predictor import predict_budget, TEXT_COLS

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="EDUCLASS AI | School Budget Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# NAVY & WHITE DESIGN SYSTEM
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --navy: #17365D;
        --navy-dark: #102744;
        --blue: #2F65A7;
        --pale-blue: #EAF1F9;
        --page: #F5F7FB;
        --border: #E1E8F0;
        --muted: #65758B;
        --white: #FFFFFF;
    }

    .stApp {
        background: var(--page);
        color: #1D2B3A;
    }

    [data-testid="stHeader"] {
        background: rgba(245, 247, 251, 0.92);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    h1, h2, h3 {
        color: var(--navy-dark) !important;
        letter-spacing: -0.02em;
    }

    p, label, .stMarkdown {
        color: #34445A;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102744 0%, #17365D 100%);
        border-right: 1px solid #243F60;
    }

    [data-testid="stSidebar"] * {
        color: #F7FAFE !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: rgba(255,255,255,0.055);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 0.55rem 0.7rem;
        margin-bottom: 0.35rem;
        transition: 0.15s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.13);
    }

    [data-testid="stMetric"] {
        background: var(--white);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 18px 20px;
        box-shadow: 0 3px 12px rgba(22, 48, 79, 0.045);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--navy-dark) !important;
        font-weight: 750;
    }
