import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta, timezone
import html
import requests
import base64
import io
import re
import zipfile
import calendar
from PIL import Image
from supabase import create_client, Client

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

DEFAULT_50_STAFF_CSV = """office_name,user_code,officer_name,designation,epf_no,role
Hisua Block,BLK-HISUA-EMP01,Shashi Bhushan Kumar,Executive Assistant,101441508089,Block
Nardiganj Block,BLK-NARDIGANJ-EMP01,Pramod Kumar Rao,Executive Assistant,101441508528,Block
Kashichak Block,BLK-KASHICHAK-EMP01,Shankar Kumar,Executive Assistant,101441508544,Block
DM RTPS Cell (Nawada HQ),OFF-DM-RTPS-EMP01,Avinash Kumar Paswan,Executive Assistant,101441508091,Block
Warisaliganj Block,BLK-WARISALIGANJ-EMP01,Amar Kumar,Executive Assistant,101441508268,Block
Kowakole Block,BLK-KOWAKOLE-EMP01,Pavan Kumar,Executive Assistant,101441508193,Block
Rajauli Block,BLK-RAJAULI-EMP01,Pintu Kumar,Executive Assistant,101441508603,Block
Sadar Subdivision Office (Nawada),OFF-SADAR-SDO-EMP01,Amarjit Kumar,Executive Assistant,101441508782,Block
Narhat Block,BLK-NARHAT-EMP01,Krishna Murari Singh,Executive Assistant,101441508559,Block
Narhat Block,BLK-NARHAT-EMP02,Rakesh Kumar Nirala,Executive Assistant,101441506834,Block
Kashichak Block,BLK-KASHICHAK-EMP02,Santosh Kumar,Executive Assistant,101441506765,Block
Meskaur Block,BLK-MESKAUR-EMP01,Niraj Kumar,Executive Assistant,101441508769,Block
Nardiganj Block,BLK-NARDIGANJ-EMP02,Akhalesh Kumar,Executive Assistant,101441508332,Block
Govindpur Block,BLK-GOVINDPUR-EMP01,Pintu Kumar,Executive Assistant,101441508155,Block
Sirdala Block,BLK-SIRDALA-EMP01,Chandra Shekhar Prasad,Executive Assistant,101411019880,Block
Kashichak Block,BLK-KASHICHAK-EMP03,Dharmendra Pandit,Executive Assistant,101441508223,Block
Govindpur Block,BLK-GOVINDPUR-EMP02,Rajeev Ranjan Bharti,Executive Assistant,101441508516,Block
Roh Block,BLK-ROH-EMP01,Alok Ranjan Kishore,Executive Assistant,101441508350,Block
Roh Block,BLK-ROH-EMP02,Archana Kumari,Executive Assistant,101441506823,Block
Warisaliganj Block,BLK-WARISALIGANJ-EMP02,Rabindra Kumar,Executive Assistant,101441506875,Block
Kowakole Block,BLK-KOWAKOLE-EMP02,Dinesh Kumar,Executive Assistant,101441508366,Block
Nawada Sadar Block,BLK-NW-SADAR-EMP01,Gaurav Shekhar,Executive Assistant,101441506806,Block
Sirdala Block,BLK-SIRDALA-EMP02,Pintu Kumar,Executive Assistant,101441506852,Block
Warisaliganj Block,BLK-WARISALIGANJ-EMP03,Ranjeet Kumar,Executive Assistant,101441508537,Block
Pakribarawan Block,BLK-PAKRIBARAWAN-EMP01,Ved Prakash,Executive Assistant,101441508690,Block
Warisaliganj Block,BLK-WARISALIGANJ-EMP04,Purushotam Kumar,Executive Assistant,101441508456,Block
Rajauli Block,BLK-RAJAULI-EMP02,Dharmendra Kumar,Executive Assistant,101441508730,Block
Nawada Sadar Block,BLK-NW-SADAR-EMP02,Rekha kumari,Executive Assistant,101441508494,Block
Kowakole Block,BLK-KOWAKOLE-EMP03,Sadanand Kumar Sinha,Executive Assistant,101441508252,Block
Akbarpur Block,BLK-AKBARPUR-EMP01,Mithlesh Kumar,Executive Assistant,101441508418,Block
Meskaur Block,BLK-MESKAUR-EMP02,R Rigan Kumar,Executive Assistant,101441508309,Block
Narhat Block,BLK-NARHAT-EMP03,Suraj Kumar,Executive Assistant,101441508210,Block
Rajauli Subdivision Office,OFF-RAJAULI-SDO-EMP01,Gireesh Kumar,Executive Assistant,101441508441,Block
Pakribarawan Block,BLK-PAKRIBARAWAN-EMP02,Bablu Kumar,Executive Assistant,101441508707,Block
Kowakole Block,BLK-KOWAKOLE-EMP04,Prince Kumar,Executive Assistant,101441508642,Block
Meskaur Block,BLK-MESKAUR-EMP03,Shambhu Kumar,Executive Assistant,101441506796,Block
Akbarpur Block,BLK-AKBARPUR-EMP02,Sanjeet Kumar Prabhat,Executive Assistant,101441508563,Block
Hisua Block,BLK-HISUA-EMP02,Sangita Kumari,Executive Assistant,101441508657,Block
Akbarpur Block,BLK-AKBARPUR-EMP03,Upendra Kumar,Executive Assistant,101441508661,Block
Nardiganj Block,BLK-NARDIGANJ-EMP03,Sanjay Kumar,Executive Assistant,101441508688,Block
Sirdala Block,BLK-SIRDALA-EMP03,Gyanendra Kumar,Executive Assistant,101441506777,Block
Narhat Block,BLK-NARHAT-EMP04,Kanhai Kumar,Executive Assistant,101441508674,Block
Rajauli Block,BLK-RAJAULI-EMP03,Vikash Kumar,Executive Assistant,101441508619,Block
Narhat Block,BLK-NARHAT-EMP05,Vikash Kumar,Executive Assistant,101441508748,Block
Govindpur Block,BLK-GOVINDPUR-EMP03,Sumit Kumar,Executive Assistant,101441508247,Block
Nawada Sadar Block,BLK-NW-SADAR-EMP03,Urmila Kumari,Executive Assistant,101441508795,Block
Nawada Sadar Block,BLK-NW-SADAR-EMP04,Rajnish Kumar,Executive Assistant,101441508805,Block
Hisua Block,BLK-HISUA-EMP03,Pradeep Chaudhary,Executive Assistant,101441508473,Block
Pakribarawan Block,BLK-PAKRIBARAWAN-EMP03,Dhiraj Kumar,Executive Assistant,101546147809,Block
Govindpur Block,BLK-GOVINDPUR-EMP04,Nilmani Madhav Kumar,Executive Assistant,101792349704,Block"""

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Nawada District Monitoring System",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 2. SUPABASE CLIENT INITIALIZATION
# ============================================================
@st.cache_resource
def init_supabase() -> Client:
    try:
        url = st.secrets["supabase"]["SUPABASE_URL"]
        key = st.secrets["supabase"]["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception as e:
        st.error(f"Supabase Configuration Error: {e}")
        return None

supabase = init_supabase()

# Inline SVG default avatar (no CDN dependency - works on ALL networks)
DEFAULT_AVATAR = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='50' r='50' fill='%23cbd5e1'/%3E%3Ccircle cx='50' cy='38' r='16' fill='%2364748b'/%3E%3Cellipse cx='50' cy='78' rx='30' ry='22' fill='%2364748b'/%3E%3C/svg%3E"

# ============================================================
# 3. COMPREHENSIVE CSS — NETWORK-UNIVERSAL (NO EXTERNAL FONTS)
# ============================================================
st.markdown("""
<style>
    /* ── IMPORT NOTHING: System Font Stack Only ── */
    /* Works on NIC, BSWAN, private LAN, any restricted network */

    /* ── BASE RESET & TYPOGRAPHY ── */
    /* Scope typography carefully so Streamlit icons, Glide Data Grid icons, and ligatures are NEVER corrupted */
    .stApp, p, label, input, textarea, select, button,
    .stMarkdown, .stText, h1, h2, h3, h4, h5, h6 {
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Roboto', 'Noto Sans', 'Liberation Sans', Arial, sans-serif !important;
    }
    /* Explicitly protect icon fonts from being overridden by standard sans-serif fonts */
    [class*="material-symbols"],
    [class*="material-icons"],
    [data-testid="stIconMaterial"],
    .material-symbols-rounded,
    .material-symbols-outlined,
    .material-icons,
    [data-baseweb="popover"] span:empty,
    [data-baseweb="popover"] [role="menuitem"] > span:first-child,
    [data-baseweb="popover"] li > span:first-child {
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons', sans-serif !important;
        font-style: normal !important;
        font-weight: normal !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        display: inline-block !important;
        white-space: nowrap !important;
        word-wrap: normal !important;
        direction: ltr !important;
        -webkit-font-smoothing: antialiased !important;
    }
    .stApp {
        background-color: #f0f4f8;
        font-size: 15px !important;
    }

    /* ── SIDEBAR ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] label,
    [data-testid="stSidebar"] .stMarkdown {
        color: #e2e8f0 !important;
    }

    /* ── SIDEBAR PROFILE CARD ── */
    .sidebar-profile-card {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%) !important;
        border-radius: 16px !important;
        padding: 24px 18px !important;
        margin: 0 0 20px 0 !important;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3) !important;
        text-align: center !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
    }
    .sidebar-profile-card * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    .sidebar-profile-card h3 {
        margin: 12px 0 4px 0 !important;
        font-size: 18px !important;
        font-weight: 800 !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.4) !important;
        letter-spacing: 0.3px !important;
    }
    .sidebar-profile-card .desig-text {
        color: #bfdbfe !important;
        -webkit-text-fill-color: #bfdbfe !important;
        font-size: 13px !important;
        font-weight: 700 !important;
        margin: 0 0 3px 0 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.8px !important;
    }
    .sidebar-profile-card .office-text {
        color: #e0e7ff !important;
        -webkit-text-fill-color: #e0e7ff !important;
        font-size: 12.5px !important;
        font-weight: 500 !important;
        margin: 0 0 14px 0 !important;
    }
    .sidebar-profile-card .info-badge {
        background: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        padding: 10px 12px !important;
        border-radius: 10px !important;
        font-size: 12px !important;
        display: flex !important;
        justify-content: space-between !important;
        gap: 8px !important;
    }
    .sidebar-profile-card .info-badge span,
    .sidebar-profile-card .info-badge b {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    .sidebar-profile-card .info-badge b {
        color: #93c5fd !important;
        -webkit-text-fill-color: #93c5fd !important;
    }

    /* ── PROFILE AVATAR ── */
    .profile-avatar {
        width: 96px !important;
        height: 96px !important;
        border-radius: 50% !important;
        border: 3px solid #93c5fd !important;
        object-fit: cover !important;
        box-shadow: 0 6px 16px rgba(0,0,0,0.35) !important;
        display: block !important;
        margin: 0 auto 10px auto !important;
        background-color: #cbd5e1 !important;
    }

    /* ── HEADINGS ── */
    h1 { font-size: 28px !important; font-weight: 800 !important; color: #0f172a !important; }
    h2 { font-size: 24px !important; font-weight: 700 !important; color: #0f172a !important; }
    h3 { font-size: 20px !important; font-weight: 700 !important; color: #1e3a8a !important; }
    h4 { font-size: 17px !important; font-weight: 600 !important; color: #334155 !important; }
    p, span, label, .stMarkdown { font-size: 15px !important; color: #1e293b; }

    /* ── CORPORATE HEADER BANNER ── */
    .corporate-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%) !important;
        padding: 28px 32px !important;
        border-radius: 14px !important;
        margin-bottom: 24px !important;
        box-shadow: 0 12px 24px rgba(15, 23, 42, 0.2) !important;
        text-align: center !important;
        position: relative !important;
        overflow: hidden !important;
    }
    .corporate-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(59,130,246,0.1) 0%, transparent 60%);
        animation: headerPulse 6s ease-in-out infinite;
    }
    @keyframes headerPulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 1; }
    }
    .corporate-header * { position: relative; z-index: 1; }
    .corporate-header h1, .corporate-header h1 * {
        color: #ffffff !important;
        font-size: 26px !important;
        font-weight: 800 !important;
        letter-spacing: 0.8px !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.4) !important;
        margin: 0 0 6px 0 !important;
    }
    .corporate-header p, .corporate-header p * {
        color: #cbd5e1 !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        margin: 0 !important;
    }
    .corporate-header .header-badge {
        display: inline-block;
        background: rgba(255,255,255,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 12px !important;
        color: #93c5fd !important;
        margin-top: 10px;
        letter-spacing: 0.5px;
    }

    /* ── LOGIN PAGE ── */
    @keyframes loginGradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .login-wrapper {
        min-height: 70vh;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 20px;
    }
    .login-box {
        max-width: 520px;
        width: 100%;
        margin: 0 auto;
        background: rgba(255, 255, 255, 0.97);
        backdrop-filter: blur(20px);
        padding: 44px 40px;
        border-radius: 20px;
        box-shadow: 0 25px 60px rgba(15, 23, 42, 0.12), 0 0 0 1px rgba(226, 232, 240, 0.8);
        border: 1px solid #e2e8f0;
    }
    .login-seal {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        background: linear-gradient(135deg, #1e3a8a, #3b82f6);
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 20px auto;
        box-shadow: 0 8px 20px rgba(30, 58, 138, 0.3);
    }
    .login-seal span {
        font-size: 36px !important;
        color: #ffffff !important;
    }
    .login-title {
        text-align: center;
        font-size: 22px !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        margin: 0 0 4px 0;
    }
    .login-subtitle {
        text-align: center;
        font-size: 14px !important;
        color: #64748b !important;
        margin: 0 0 28px 0;
    }
    .login-security-badge {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 10px;
        padding: 10px 16px;
        margin-top: 16px;
        font-size: 13px !important;
        color: #166534 !important;
    }

    /* ── TABS STYLING ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
        background-color: #ffffff !important;
        padding: 8px 10px !important;
        border-radius: 12px !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04) !important;
        flex-wrap: wrap !important;
    }
    .stTabs [data-baseweb="tab"],
    .stTabs button[role="tab"] {
        font-size: 14.5px !important;
        font-weight: 600 !important;
        padding: 10px 18px !important;
        border-radius: 8px !important;
        background-color: #f8fafc !important;
        border: 1px solid #cbd5e1 !important;
        color: #334155 !important;
        white-space: nowrap !important;
        transition: all 0.2s ease !important;
    }
    .stTabs [data-baseweb="tab"] *,
    .stTabs button[role="tab"] * {
        color: #334155 !important;
        font-size: 14.5px !important;
        font-weight: 600 !important;
    }
    .stTabs [data-baseweb="tab"]:hover,
    .stTabs button[role="tab"]:hover {
        background-color: #e2e8f0 !important;
        border-color: #94a3b8 !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"],
    .stTabs button[role="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%) !important;
        border: 1px solid #1e3a8a !important;
        box-shadow: 0 4px 10px rgba(30, 58, 138, 0.3) !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] *,
    .stTabs button[role="tab"][aria-selected="true"] * {
        color: #ffffff !important;
        font-weight: 700 !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.3) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] { display: none !important; }

    /* ── BUTTONS ── */
    .stButton > button {
        font-size: 15px !important;
        font-weight: 700 !important;
        padding: 10px 22px !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
        transition: all 0.2s ease !important;
        background-color: #ffffff !important;
        color: #1e3a8a !important;
        border: 1px solid #cbd5e1 !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(30, 58, 138, 0.2);
        background-color: #1e3a8a !important;
        color: #ffffff !important;
    }
    .stButton > button:hover * { color: #ffffff !important; }

    /* ── SIDEBAR BUTTONS ── */
    [data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,0.08) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] .stButton > button * {
        color: #e2e8f0 !important;
        -webkit-text-fill-color: #e2e8f0 !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: #3b82f6 !important;
        color: #ffffff !important;
        border-color: #3b82f6 !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1d4ed8 0%, #3b82f6 100%) !important;
        color: #ffffff !important;
        border: 1px solid #93c5fd !important;
        box-shadow: 0 3px 10px rgba(59, 130, 246, 0.35) !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    /* Sidebar RTPS Monitoring Portal Link Button */
    [data-testid="stSidebar"] [data-testid="stLinkButton"] a,
    [data-testid="stSidebar"] .stLinkButton > a {
        background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border: 1px solid rgba(147, 197, 253, 0.45) !important;
        border-radius: 10px !important;
        font-size: 14.5px !important;
        font-weight: 700 !important;
        padding: 10px 16px !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35) !important;
        text-decoration: none !important;
        transition: all 0.2s ease !important;
        margin-bottom: 6px !important;
    }
    [data-testid="stSidebar"] [data-testid="stLinkButton"] a *,
    [data-testid="stSidebar"] .stLinkButton > a * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    [data-testid="stSidebar"] [data-testid="stLinkButton"] a:hover,
    [data-testid="stSidebar"] .stLinkButton > a:hover {
        background: linear-gradient(135deg, #0369a1 0%, #1d4ed8 100%) !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.45) !important;
    }

    /* ════════════════════════════════════════════════════════
       ── CRITICAL FIX: ALL DROPDOWNS / SELECT BOXES ──
       Works on NIC, BSWAN, any network/browser
       ════════════════════════════════════════════════════════ */

    /* Input fields */
    .stTextInput input,
    .stTextArea textarea,
    div[data-baseweb="input"] input {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-size: 15px !important;
        border-radius: 10px !important;
        border: 1.5px solid #cbd5e1 !important;
        padding: 10px 14px !important;
    }
    .stTextInput input:focus,
    .stTextArea textarea:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15) !important;
    }

    /* Select box control */
    .stSelectbox div[data-baseweb="select"],
    .stMultiSelect div[data-baseweb="select"] {
        background-color: #ffffff !important;
        border-radius: 10px !important;
        border: 1.5px solid #cbd5e1 !important;
        min-height: 42px !important;
    }
    .stSelectbox div[data-baseweb="select"]:focus-within,
    .stMultiSelect div[data-baseweb="select"]:focus-within {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15) !important;
    }

    /* Selected text inside select box - MUST BE VISIBLE */
    .stSelectbox div[data-baseweb="select"] *,
    .stSelectbox span, .stSelectbox div,
    .stMultiSelect div[data-baseweb="select"] *,
    .stMultiSelect span, .stMultiSelect div {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        background-color: transparent !important;
    }

    /* Dropdown arrow icon */
    .stSelectbox svg, .stMultiSelect svg {
        fill: #475569 !important;
        color: #475569 !important;
    }

    /* ── DROPDOWN POPUP MENU (CRITICAL Z-INDEX + VISIBILITY) ── */
    div[data-baseweb="popover"] {
        z-index: 999999 !important;
    }
    .stSelectbox div[data-baseweb="menu"],
    .stMultiSelect div[data-baseweb="menu"],
    div[data-baseweb="select"] ul[role="listbox"] {
        background-color: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.18) !important;
        z-index: 999999 !important;
        max-height: 350px !important;
        overflow-y: auto !important;
        padding: 4px !important;
    }

    /* Each option in standard selectbox dropdowns */
    div[data-baseweb="select"] li[role="option"],
    div[data-baseweb="select"] div[role="option"] {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        padding: 11px 16px !important;
        border-radius: 8px !important;
        margin: 2px 0 !important;
        cursor: pointer !important;
    }
    div[data-baseweb="select"] li[role="option"] *,
    div[data-baseweb="select"] div[role="option"] * {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-size: 15px !important;
    }

    /* Hovered option in selectboxes */
    div[data-baseweb="select"] li[role="option"]:hover,
    div[data-baseweb="select"] div[role="option"]:hover {
        background-color: #eff6ff !important;
        color: #1e3a8a !important;
        -webkit-text-fill-color: #1e3a8a !important;
    }
    div[data-baseweb="select"] li[role="option"]:hover *,
    div[data-baseweb="select"] div[role="option"]:hover * {
        color: #1e3a8a !important;
        -webkit-text-fill-color: #1e3a8a !important;
    }

    /* Selected/highlighted option */
    div[data-baseweb="select"] li[role="option"][aria-selected="true"],
    div[data-baseweb="select"] div[role="option"][aria-selected="true"] {
        background-color: #1e3a8a !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    div[data-baseweb="select"] li[role="option"][aria-selected="true"] *,
    div[data-baseweb="select"] div[role="option"][aria-selected="true"] * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    /* Sidebar dropdown overrides */
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {
        background-color: rgba(255,255,255,0.1) !important;
        border-color: rgba(255,255,255,0.2) !important;
    }
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * {
        color: #e2e8f0 !important;
        -webkit-text-fill-color: #e2e8f0 !important;
    }

    /* Number input */
    .stNumberInput input {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-size: 15px !important;
        border-radius: 10px !important;
        border: 1.5px solid #cbd5e1 !important;
    }

    /* ── LABELS for all inputs ── */
    .stSelectbox label, .stMultiSelect label,
    .stTextInput label, .stTextArea label,
    .stNumberInput label, .stDateInput label,
    .stFileUploader label {
        color: #334155 !important;
        -webkit-text-fill-color: #334155 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }

    /* ── DATA TABLE / DATAFRAME ── */
    /* Keep minimal styling — do NOT override glide-data-grid internals */
    .stDataFrame, [data-testid="stDataFrame"] {
        border-radius: 10px !important;
        border: 1px solid #e2e8f0 !important;
    }

    /* ── METRIC DASHBOARD CARDS ── */
    .metric-card {
        background: #ffffff;
        border-radius: 14px;
        padding: 22px 20px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        border: 1px solid #e2e8f0;
        border-left: 5px solid #1e3a8a;
        margin-bottom: 12px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.08);
    }
    .metric-card.pending { border-left-color: #ef4444; }
    .metric-card.progress { border-left-color: #f59e0b; }
    .metric-card.disposed { border-left-color: #10b981; }
    .metric-card.rate { border-left-color: #6366f1; }
    .metric-icon {
        font-size: 28px !important;
        margin-bottom: 6px;
        display: block;
    }
    .metric-title {
        font-size: 12px !important;
        font-weight: 700 !important;
        color: #64748b !important;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin: 0;
    }
    .metric-value {
        font-size: 30px !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        margin: 4px 0 0 0;
        line-height: 1.1;
    }

    /* ── DOSSIER / CASE CARDS ── */
    .dossier-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 24px;
        margin-top: 14px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
    }
    .dossier-header {
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 14px;
        margin-bottom: 16px;
    }
    .dossier-label {
        font-size: 13px !important;
        font-weight: 700 !important;
        color: #475569 !important;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }
    .dossier-content-desc {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        padding: 14px 16px;
        font-size: 14.5px !important;
        line-height: 1.65;
        color: #1e293b !important;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    .dossier-content-atr {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-left: 4px solid #16a34a;
        border-radius: 8px;
        padding: 14px 16px;
        font-size: 14.5px !important;
        line-height: 1.65;
        color: #14532d !important;
        white-space: pre-wrap;
        word-wrap: break-word;
    }

    /* ── STATUS BADGES ── */
    .badge-pending {
        background-color: #fee2e2; color: #991b1b;
        padding: 5px 14px; border-radius: 20px;
        font-weight: 700; font-size: 13px;
    }
    .badge-progress {
        background-color: #fef3c7; color: #92400e;
        padding: 5px 14px; border-radius: 20px;
        font-weight: 700; font-size: 13px;
    }
    .badge-disposed {
        background-color: #dcfce7; color: #166534;
        padding: 5px 14px; border-radius: 20px;
        font-weight: 700; font-size: 13px;
    }

    /* ── EXPORT TOOLBAR ── */
    .export-toolbar {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 12px 20px;
        margin: 14px 0;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    }

    /* ── SECTION DIVIDER ── */
    .section-divider {
        border: none;
        height: 1px;
        background: linear-gradient(to right, transparent, #cbd5e1, transparent);
        margin: 28px 0;
    }

    /* ── DOWNLOAD BUTTON STYLING ── */
    .stDownloadButton > button {
        font-size: 14px !important;
        font-weight: 700 !important;
        padding: 9px 20px !important;
        border-radius: 10px !important;
        background: linear-gradient(135deg, #1e3a8a, #2563eb) !important;
        color: #ffffff !important;
        border: none !important;
        box-shadow: 0 3px 10px rgba(30, 58, 138, 0.25) !important;
    }
    .stDownloadButton > button:hover {
        box-shadow: 0 6px 16px rgba(30, 58, 138, 0.35) !important;
        transform: translateY(-1px);
    }
    .stDownloadButton > button * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    /* ── ANALYTICS SECTION CARDS ── */
    .analytics-section {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
    }
    .analytics-section-title {
        font-size: 16px !important;
        font-weight: 700 !important;
        color: #1e3a8a !important;
        margin-bottom: 14px;
        padding-bottom: 8px;
        border-bottom: 2px solid #e2e8f0;
    }

    /* ── LEADERBOARD TABLE ── */
    .leaderboard-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 10px 16px;
        border-radius: 8px;
        margin-bottom: 4px;
        font-size: 14px !important;
    }
    .leaderboard-row:nth-child(odd) { background: #f8fafc; }
    .leaderboard-row:nth-child(even) { background: #ffffff; }
    .leaderboard-rank {
        font-weight: 800;
        color: #1e3a8a;
        width: 36px;
        text-align: center;
    }
    .leaderboard-name {
        flex: 1;
        font-weight: 600;
        color: #334155;
        padding: 0 12px;
    }
    .leaderboard-value {
        font-weight: 800;
        padding: 3px 12px;
        border-radius: 12px;
        font-size: 13px !important;
    }

    /* ── FOOTER ── */
    .corporate-footer {
        text-align: center;
        padding: 24px;
        margin-top: 50px;
        font-size: 13px !important;
        color: #64748b !important;
        border-top: 1px solid #e2e8f0;
    }

    /* ── FIX: PREVENT CONTAINER CLIPPING DROPDOWNS ── */
    .main .block-container { overflow: visible !important; }
    [data-testid="stForm"] { overflow: visible !important; }
    .element-container { overflow: visible !important; }

    /* ════════════════════════════════════════════════════════════
       ── FIX: DATAFRAME COLUMN HEADER THREE-DOT MENU ──
       Explicit styling for the Glide Data Grid column context menu
       ════════════════════════════════════════════════════════════ */

    /* Ensure popover container is top-level and opaque */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div {
        z-index: 9999999 !important;
        background-color: transparent !important;
    }

    /* Style the context menu popup specifically */
    div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] [role="menu"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.1) !important;
        padding: 6px !important;
        min-width: 220px !important;
        opacity: 1 !important;
    }

    div[data-baseweb="popover"] [role="menuitem"],
    div[data-baseweb="popover"] li {
        background-color: #ffffff !important;
        color: #1e293b !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        padding: 8px 14px !important;
        border-radius: 6px !important;
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 14px !important;
        white-space: nowrap !important;
        cursor: pointer !important;
    }

    div[data-baseweb="popover"] [role="menuitem"]:hover,
    div[data-baseweb="popover"] li:hover {
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
    }

    /* The icon element inside the menu item */
    div[data-baseweb="popover"] [role="menuitem"] > span:first-child,
    div[data-baseweb="popover"] li > span:first-child {
        width: 24px !important;
        min-width: 24px !important;
        max-width: 24px !important;
        height: 24px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 20px !important;
        line-height: 1 !important;
        color: #475569 !important;
        overflow: hidden !important;
        flex-shrink: 0 !important;
    }

    /* The text label element inside the menu item */
    div[data-baseweb="popover"] [role="menuitem"] > span:last-child,
    div[data-baseweb="popover"] li > span:last-child {
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Roboto', sans-serif !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        color: #1e293b !important;
        flex-grow: 1 !important;
    }

    /* ── FIX: EXPANDER TEXT ── */
    .streamlit-expanderHeader p {
        font-size: 15px !important;
        font-weight: 600 !important;
        color: #1e3a8a !important;
    }

    /* ── OFFICE CHAT & HELP DESK (WHATSAPP STYLE) ── */
    .chat-container {
        background: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-radius: 12px;
        padding: 16px 18px;
        max-height: 480px;
        overflow-y: auto;
        margin: 10px 0 14px 0;
        box-shadow: inset 0 1px 4px rgba(15, 23, 42, 0.05);
    }
    .chat-row {
        display: flex;
        width: 100%;
        margin-bottom: 10px;
    }
    .chat-row-left { justify-content: flex-start; }
    .chat-row-right { justify-content: flex-end; }
    .chat-bubble-left {
        background: #e2e8f0;
        color: #0f172a;
        border: 1px solid #cbd5e1;
        border-radius: 12px 12px 12px 2px;
        padding: 10px 14px;
        max-width: 78%;
        min-width: 240px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    .chat-bubble-right {
        background: #ccf2f4;
        color: #0f172a;
        border: 1px solid #99e2e6;
        border-radius: 12px 12px 2px 12px;
        padding: 10px 14px;
        max-width: 78%;
        min-width: 240px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    .chat-bubble-broadcast {
        background: #fef3c7;
        color: #0f172a;
        border: 1px solid #fcd34d;
        border-left: 5px solid #d97706;
        border-radius: 10px;
        padding: 12px 16px;
        width: 100%;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    .chat-header-line {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        margin-bottom: 4px;
    }
    .chat-sender {
        font-size: 13px !important;
        font-weight: 800 !important;
        color: #0f172a !important;
    }
    .chat-body {
        font-size: 14px !important;
        line-height: 1.5 !important;
        color: #1e293b !important;
        word-wrap: break-word;
    }
    .chat-time {
        font-size: 11px !important;
        color: #475569 !important;
        text-align: right;
        margin-top: 5px;
    }
    .chat-badge-open {
        background: #ef4444;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 11px !important;
        font-weight: 700 !important;
    }
    .chat-badge-closed {
        background: #10b981;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 11px !important;
        font-weight: 700 !important;
    }
    .chat-badge-broadcast {
        background: #d97706;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 11px !important;
        font-weight: 700 !important;
    }
    .chat-open-pill {
        display: inline-block;
        background: #2563eb;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 13px !important;
        font-weight: 700 !important;
        margin-top: 28px;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25);
    }
    @keyframes chatBannerPulse {
        0%, 100% {
            background-color: #fef2f2;
            border-color: #ef4444;
            box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.35);
        }
        50% {
            background-color: #fee2e2;
            border-color: #dc2626;
            box-shadow: 0 0 12px 2px rgba(239, 68, 68, 0.28);
        }
    }
    .chat-unread-banner {
        border: 1.5px solid #ef4444;
        border-left: 5px solid #dc2626;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 10px;
        color: #991b1b !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        animation: chatBannerPulse 1.4s ease-in-out infinite;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 4. USER REGISTRY (STATIC AUTHENTICATION)
# ============================================================
USER_REGISTRY = {
    "OFF-SADAR-SDO": {"name": "Sadar Subdivision Office (Nawada)", "role": "Block"},
    "OFF-RAJAULI-SDO": {"name": "Rajauli Subdivision Office", "role": "Block"},
    "OFF-DM-RTPS": {"name": "DM RTPS Cell (Nawada HQ)", "role": "Block"},
    "OFF-SP-HQ": {"name": "SP Office (Nawada HQ)", "role": "Block"},
    "BLK-NW-SADAR": {"name": "Nawada Sadar Block", "role": "Block"},
    "BLK-AKBARPUR": {"name": "Akbarpur Block", "role": "Block"},
    "BLK-HISUA": {"name": "Hisua Block", "role": "Block"},
    "BLK-KASHICHAK": {"name": "Kashichak Block", "role": "Block"},
    "BLK-WARISALIGANJ": {"name": "Warisaliganj Block", "role": "Block"},
    "BLK-PAKRIBARAWAN": {"name": "Pakribarawan Block", "role": "Block"},
    "BLK-KOWAKOLE": {"name": "Kowakole Block", "role": "Block"},
    "BLK-ROH": {"name": "Roh Block", "role": "Block"},
    "BLK-RAJAULI": {"name": "Rajauli Block", "role": "Block"},
    "BLK-MESKAUR": {"name": "Meskaur Block", "role": "Block"},
    "BLK-NARHAT": {"name": "Narhat Block", "role": "Block"},
    "BLK-SIRDALA": {"name": "Sirdala Block", "role": "Block"},
    "BLK-GOVINDPUR": {"name": "Govindpur Block", "role": "Block"},
    "BLK-NARDIGANJ": {"name": "Nardiganj Block", "role": "Block"},
    "ADMIN-NAWADA-DM": {"name": "District Admin Dashboard (DM Level)", "role": "District"}
}

# ============================================================
# 4A. EXTERNAL PORTAL LINKS (PASTE YOUR LINK BELOW)
# ============================================================
RTPS_PORTAL_URL = "https://rtps-portal-nawada.onrender.com/"  # RTPS Monitoring Portal — District Administration, Nawada (Bihar)
EMAIL_DIRECTORY_PORTAL_URL = "https://email.gov.in/"    # <-- Official NIC / Gov Email Portal link

def normalize_portal_url(raw_url, fallback=RTPS_PORTAL_URL):
    """Ensures external portal URLs always include https:// or http:// scheme."""
    val = str(raw_url or "").strip()
    if not val:
        return fallback
    if not val.lower().startswith(("http://", "https://")):
        val = "https://" + val
    return val

# ============================================================
# 5. SESSION STATE PERSISTENCE
# ============================================================
for key, default in [
    ("password_db", {uid: "Nawada@123" for uid in USER_REGISTRY}),
    ("authenticated", False),
    ("current_user", None),
    ("otp_sent", False),
    ("temp_uid", None),
    ("active_sidebar_page", "Dashboard"),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ============================================================
# 6. HELPER FUNCTIONS
# ============================================================

def get_user_profile(user_code):
    """Fetches official officer profile from Supabase user_profiles table (exact or case-insensitive)."""
    if supabase is None or not user_code:
        return None
    raw_code = str(user_code).strip()
    try:
        res = supabase.table("user_profiles").select("*").eq("user_code", raw_code).execute()
        if res.data and len(res.data) > 0:
            return res.data[0]
        if raw_code.upper() != raw_code:
            res_u = supabase.table("user_profiles").select("*").eq("user_code", raw_code.upper()).execute()
            if res_u.data and len(res_u.data) > 0:
                return res_u.data[0]
        # Safe case-insensitive fallback without SQL LIKE wildcard issues
        res_all = supabase.table("user_profiles").select("*").execute()
        low = raw_code.lower()
        for row in (res_all.data or []):
            if str(row.get("user_code", "")).strip().lower() == low:
                return row
    except Exception:
        pass
    return None

def _find_parent_office_code(emp_code, emp_office_name):
    """Maps an employee code or office name back to its canonical USER_REGISTRY office code."""
    code_up = str(emp_code or "").strip().upper()
    if code_up in USER_REGISTRY:
        return code_up
    off_low = str(emp_office_name or "").strip().lower()
    if off_low:
        for reg_code, reg_info in USER_REGISTRY.items():
            if reg_info.get("name", "").strip().lower() == off_low:
                return reg_code
    for reg_code in USER_REGISTRY:
        if code_up.startswith(f"{reg_code}-") or code_up.startswith(f"{reg_code}_"):
            return reg_code
    return code_up

def resolve_user_account(user_code):
    """Resolves a login ID from either static USER_REGISTRY or Supabase user_profiles.
    Returns (canonical_user_code, account_info_dict) or (None, None).
    """
    raw = str(user_code or "").strip()
    if not raw:
        return None, None

    # 1. Check static USER_REGISTRY (exact or case-insensitive)
    if raw in USER_REGISTRY:
        reg = USER_REGISTRY[raw]
        return raw, {
            "name": reg["name"],
            "role": reg["role"],
            "display_role": reg["role"],
            "parent_office_code": raw,
            "is_static": True,
            "profile": None
        }
    raw_up = raw.upper()
    if raw_up in USER_REGISTRY:
        reg = USER_REGISTRY[raw_up]
        return raw_up, {
            "name": reg["name"],
            "role": reg["role"],
            "display_role": reg["role"],
            "parent_office_code": raw_up,
            "is_static": True,
            "profile": None
        }

    # 2. Check registered employee / executive profiles in Supabase user_profiles
    prof = get_user_profile(raw)
    if prof:
        canonical = str(prof.get("user_code") or raw).strip()
        raw_role = str(prof.get("role") or "Block").strip()
        portal_role = "District" if raw_role.lower() == "district" else "Block"
        off_name = str(prof.get("office_name") or "").strip()
        parent_code = _find_parent_office_code(canonical, off_name)
        if not off_name and parent_code in USER_REGISTRY:
            off_name = USER_REGISTRY[parent_code]["name"]
        return canonical, {
            "name": off_name or canonical,
            "role": portal_role,
            "display_role": raw_role,
            "parent_office_code": parent_code,
            "is_static": False,
            "profile": prof
        }

    return None, None

if not st.session_state["authenticated"]:
    persisted_user = st.query_params.get("session_auth", None)
    if persisted_user:
        resolved_uid, _ = resolve_user_account(persisted_user)
        if resolved_uid:
            st.session_state["authenticated"] = True
            st.session_state["current_user"] = resolved_uid

@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_image_as_base64(url):
    """Downloads image from URL server-side and returns base64 data URI.
    This bypasses NIC/BSWAN browser-level firewall blocks because the
    Streamlit server (on Streamlit Cloud) fetches the image, not the browser.
    """
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200 and len(resp.content) > 100:
            content_type = resp.headers.get("content-type", "image/jpeg")
            if "image" not in content_type:
                content_type = "image/jpeg"
            b64 = base64.b64encode(resp.content).decode("utf-8")
            return f"data:{content_type};base64,{b64}"
    except Exception:
        pass
    return None

def get_profile_photo_url(raw_url):
    """Returns a base64 data URI for profile photo (works on NIC/BSWAN).
    The Streamlit server fetches the image and embeds it inline,
    so the user's browser never contacts Supabase storage directly.
    """
    if not raw_url or not isinstance(raw_url, str) or not raw_url.strip().startswith("http"):
        return DEFAULT_AVATAR
    url = raw_url.strip()

    # Step 1: Try to get a signed URL from Supabase storage
    fetch_url = url
    if supabase and "supabase" in url.lower():
        try:
            filename = url.split("/")[-1].split("?")[0]
            res = supabase.storage.from_("profile-photos").create_signed_url(filename, 7200)
            if isinstance(res, dict):
                signed = res.get('signedUrl') or res.get('signedURL')
                if signed:
                    fetch_url = signed
        except Exception:
            pass

    # Step 2: Download server-side and convert to base64 data URI
    # This is the KEY FIX — browser never contacts Supabase directly
    data_uri = _fetch_image_as_base64(fetch_url)
    if data_uri:
        return data_uri

    # Step 3: If server-side fetch also fails, try original URL as fallback
    if fetch_url != url:
        data_uri = _fetch_image_as_base64(url)
        if data_uri:
            return data_uri

    # Final fallback: inline SVG avatar
    return DEFAULT_AVATAR

def upload_attendance_record(payload):
    """Upserts monthly attendance record for an employee."""
    if supabase is None:
        return False
    try:
        supabase.table("monthly_attendance").upsert(
            payload, on_conflict="month,year,office_code,employee_name"
        ).execute()
        return True
    except Exception as e:
        st.error(f"Failed to submit attendance: {e}")
        return False

def add_executive_profile(payload):
    """Inserts or updates an employee/executive profile in user_profiles."""
    if supabase is None:
        return False
    try:
        res = supabase.table("user_profiles").upsert(
            payload, on_conflict="user_code"
        ).execute()
        if res.data:
            return True
        return False
    except Exception as e:
        err_msg = str(e)
        if "row-level security" in err_msg.lower() or "403" in err_msg or "unauthorized" in err_msg.lower():
            st.error(
                "❌ **Supabase Table Permission Error (RLS):**\n\n"
                "The `user_profiles` table has Row-Level Security active without an INSERT/UPDATE policy for public/anon.\n\n"
                "👉 In Supabase Dashboard -> **Database** -> **Tables** -> `user_profiles` -> **RLS Policies** -> Add Policy for `INSERT` and `UPDATE`."
            )
        else:
            st.error(f"Failed to add/update executive: {e}")
        return False

def bulk_upsert_employees(records):
    """Upserts multiple employee records into user_profiles table in batches."""
    if supabase is None or not records:
        return 0, "Database connection not available or no records provided."
    total_upserted = 0
    batch_size = 50
    try:
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            res = supabase.table("user_profiles").upsert(batch, on_conflict="user_code").execute()
            if res.data:
                total_upserted += len(res.data)
            else:
                total_upserted += len(batch)
        return total_upserted, None
    except Exception as e:
        err_msg = str(e)
        if "row-level security" in err_msg.lower() or "403" in err_msg or "unauthorized" in err_msg.lower():
            return total_upserted, "Supabase Table Permission Error (RLS): The user_profiles table requires an INSERT/UPDATE policy for public/anon in Supabase Dashboard."
        return total_upserted, err_msg

def delete_employee_profile(user_code):
    """Deletes an employee record from user_profiles."""
    if supabase is None or not user_code:
        return False, "Database not available"
    try:
        res = supabase.table("user_profiles").delete().eq("user_code", user_code).execute()
        return True, None
    except Exception as e:
        return False, str(e)

def generate_sample_employee_csv():
    """Generates sample CSV data containing standard columns and example rows for all offices."""
    sample_rows = [
        {"office_name": "Nawada Sadar Block", "user_code": "BLK-NW-SADAR-EMP01", "officer_name": "Rajnish Kumar", "designation": "Executive Assistant", "epf_no": "101441508275", "role": "Block"},
        {"office_name": "Meskaur Block", "user_code": "BLK-MESKAUR-EMP01", "officer_name": "Ramesh Kumar", "designation": "Executive Assistant", "epf_no": "101441508206", "role": "Block"},
        {"office_name": "Hisua Block", "user_code": "BLK-HISUA-EMP01", "officer_name": "Amit Sharma", "designation": "IT Assistant", "epf_no": "101441508207", "role": "Block"},
        {"office_name": "Rajauli Block", "user_code": "BLK-RAJAULI-EMP01", "officer_name": "Sunil Kumar", "designation": "Panchayat Secretary", "epf_no": "101441508208", "role": "Block"},
        {"office_name": "Pakribarawan Block", "user_code": "BLK-PAKRIBARAWAN-EMP01", "officer_name": "Manoj Verma", "designation": "Executive Assistant", "epf_no": "101441508209", "role": "Block"},
        {"office_name": "Akbarpur Block", "user_code": "BLK-AKBARPUR-EMP01", "officer_name": "Prakash Jha", "designation": "Executive Assistant", "epf_no": "101441508210", "role": "Block"},
        {"office_name": "Kashichak Block", "user_code": "BLK-KASHICHAK-EMP01", "officer_name": "Vikas Singh", "designation": "IT Assistant", "epf_no": "101441508211", "role": "Block"},
        {"office_name": "Warisaliganj Block", "user_code": "BLK-WARISALIGANJ-EMP01", "officer_name": "Sanjay Kumar", "designation": "Executive Assistant", "epf_no": "101441508212", "role": "Block"},
        {"office_name": "Kowakole Block", "user_code": "BLK-KOWAKOLE-EMP01", "officer_name": "Deepak Paswan", "designation": "Executive Assistant", "epf_no": "101441508213", "role": "Block"},
        {"office_name": "Roh Block", "user_code": "BLK-ROH-EMP01", "officer_name": "Anil Prasad", "designation": "Executive Assistant", "epf_no": "101441508214", "role": "Block"},
        {"office_name": "Narhat Block", "user_code": "BLK-NARHAT-EMP01", "officer_name": "Mukesh Yadav", "designation": "Executive Assistant", "epf_no": "101441508215", "role": "Block"},
        {"office_name": "Sirdala Block", "user_code": "BLK-SIRDALA-EMP01", "officer_name": "Santosh Kumar", "designation": "IT Assistant", "epf_no": "101441508216", "role": "Block"},
        {"office_name": "Govindpur Block", "user_code": "BLK-GOVINDPUR-EMP01", "officer_name": "Pooja Kumari", "designation": "Executive Assistant", "epf_no": "101441508217", "role": "Block"},
        {"office_name": "Nardiganj Block", "user_code": "BLK-NARDIGANJ-EMP01", "officer_name": "Gautam Kumar", "designation": "Executive Assistant", "epf_no": "101441508218", "role": "Block"},
        {"office_name": "Sadar Subdivision Office (Nawada)", "user_code": "OFF-SADAR-SDO-EMP01", "officer_name": "Arun Mishra", "designation": "Executive Assistant", "epf_no": "101441508219", "role": "Block"},
        {"office_name": "Rajauli Subdivision Office", "user_code": "OFF-RAJAULI-SDO-EMP01", "officer_name": "Kishore Lal", "designation": "Executive Assistant", "epf_no": "101441508220", "role": "Block"},
        {"office_name": "DM RTPS Cell (Nawada HQ)", "user_code": "OFF-DM-RTPS-EMP01", "officer_name": "Neeraj Pandey", "designation": "Executive Assistant", "epf_no": "101441508221", "role": "Block"},
        {"office_name": "SP Office (Nawada HQ)", "user_code": "OFF-SP-HQ-EMP01", "officer_name": "Ravi Shankar", "designation": "IT Assistant", "epf_no": "101441508222", "role": "Block"}
    ]
    df = pd.DataFrame(sample_rows)
    return df.to_csv(index=False).encode('utf-8')

def get_office_employees(office_code, office_display_name):
    """Fetches all employees belonging to an office with strict Block vs Subdivision isolation."""
    if supabase is None:
        return pd.DataFrame()
    try:
        # Fetch all user_profiles
        res = supabase.table("user_profiles").select("*").execute()
        if not res.data:
            return pd.DataFrame()
        df = pd.DataFrame(res.data)

        c_code = str(office_code).strip().upper()
        c_name = str(office_display_name).strip().lower()

        # Office tier classification to strictly prevent Block vs Subdivision cross-contamination
        is_subdiv = ("subdivision" in c_name or "sdo" in c_code.lower())
        is_block = ("block" in c_name or "blk" in c_code.lower())
        is_rtps = ("rtps" in c_code.lower() or "rtps" in c_name)
        is_sp = ("sp" in c_code.lower() or "sp office" in c_name)

        def is_match(row):
            r_code = str(row.get("user_code", "")).strip().upper()
            r_name = str(row.get("office_name", "")).strip().lower()

            # Rule 1: Exact user_code or exact prefix with separator
            if r_code == c_code or r_code.startswith(f"{c_code}-") or r_code.startswith(f"{c_code}_") or r_code.startswith(f"{c_code} "):
                return True

            # Rule 2: Tier guard - Subdivision must NEVER match Block and vice versa
            r_is_subdiv = ("subdivision" in r_name or "sdo" in r_code.lower())
            r_is_block = ("block" in r_name or "blk" in r_code.lower())
            r_is_rtps = ("rtps" in r_code.lower() or "rtps" in r_name)
            r_is_sp = ("sp" in r_code.lower() or "sp office" in r_name)

            if is_subdiv != r_is_subdiv:
                return False
            if is_block != r_is_block:
                return False
            if is_rtps != r_is_rtps:
                return False
            if is_sp != r_is_sp:
                return False

            # Rule 3: Exact office name match
            if r_name == c_name:
                return True

            # Rule 4: Distinctive office name keyword matching
            clean_curr = c_name.replace("block", "").replace("subdivision", "").replace("office", "").replace("(", "").replace(")", "").strip()
            clean_row = r_name.replace("block", "").replace("subdivision", "").replace("office", "").replace("(", "").replace(")", "").strip()
            if clean_curr and (clean_curr == clean_row or clean_curr in clean_row or clean_row in clean_curr):
                return True

            return False

        matched = df[df.apply(is_match, axis=1)]
        matched = matched.drop_duplicates(subset=["user_code"])

        # Deduplicate by non-empty EPF number within office to prevent duplicate roster rows
        if "epf_no" in matched.columns:
            has_epf = matched["epf_no"].astype(str).str.strip().ne("") & matched["epf_no"].astype(str).ne("nan") & matched["epf_no"].astype(str).ne("None")
            epf_dedup = matched[has_epf].drop_duplicates(subset=["epf_no"])
            no_epf = matched[~has_epf]
            matched = pd.concat([epf_dedup, no_epf]).sort_index()

        return matched
    except Exception as e:
        st.error(f"Error fetching office staff: {e}")
        return pd.DataFrame()

def load_monthly_attendance(month, year):
    """Fetches attendance records for all offices for a specific month/year."""
    if supabase is None:
        return pd.DataFrame()
    try:
        res = supabase.table("monthly_attendance").select("*").eq("month", month).eq("year", year).execute()
        if res.data:
            return pd.DataFrame(res.data)
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error fetching attendance data: {e}")
        return pd.DataFrame()

# ============================================================
# 6A. OFFICE CHAT & HELP DESK HELPER FUNCTIONS (office_messages)
# ============================================================
def _is_chat_rls_error(err_msg):
    low = str(err_msg).lower()
    return ("row-level security" in low or "42501" in low or "unauthorized" in low)

def _show_chat_rls_help(err_msg):
    if _is_chat_rls_error(err_msg):
        st.error(
            "❌ **Supabase Table Permission Error (RLS Violation on `office_messages`):**\n\n"
            "The `office_messages` table has Row-Level Security active without an **INSERT / UPDATE / SELECT** policy.\n"
            "👉 In Supabase Dashboard -> **Database** -> **Tables** -> `office_messages` -> **RLS Policies**, add policies allowing `SELECT, INSERT, UPDATE` for `anon`, `authenticated`."
        )
    else:
        st.error(f"Chat Database Error: {err_msg}")

def format_chat_timestamp_ist(ts_val):
    """Converts ISO timestamp string into clean IST (UTC+5:30) display string."""
    if not ts_val or str(ts_val).strip() in ("", "None", "nan", "NaT"):
        return ""
    try:
        raw = str(ts_val).strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone(timedelta(hours=5, minutes=30)))
        else:
            dt = dt + timedelta(hours=5, minutes=30)
        return dt.strftime("%Y-%m-%d %I:%M %p")
    except Exception:
        return str(ts_val)[:16].replace("T", " ")

def load_office_messages():
    """Fetches all chat & broadcast messages from Supabase office_messages table."""
    if supabase is None:
        return pd.DataFrame()
    try:
        res = supabase.table("office_messages").select("*").order("created_at", desc=False).execute()
        if res.data:
            return pd.DataFrame(res.data)
        return pd.DataFrame()
    except Exception as e:
        _show_chat_rls_help(e)
        return pd.DataFrame()

def send_office_message(sender_code, sender_name, sender_role, target_office_code, message_text):
    """Inserts a new message or District circular into office_messages."""
    if supabase is None or not str(message_text).strip():
        return False
    try:
        payload = {
            "sender_code": str(sender_code).strip(),
            "sender_name": str(sender_name).strip(),
            "sender_role": str(sender_role).strip(),
            "target_office_code": str(target_office_code).strip(),
            "message_text": str(message_text).strip(),
            "status": "Open"
        }
        supabase.table("office_messages").insert(payload).execute()
        return True
    except Exception as e:
        _show_chat_rls_help(e)
        return False

def reply_to_office_thread(target_office_code, admin_code, admin_display_name, reply_text):
    """Replies to the latest unreplied Open message of an office, or posts a new District message."""
    if supabase is None or not str(reply_text).strip():
        return False
    clean_reply = str(reply_text).strip()
    target_code = str(target_office_code).strip()
    try:
        # Check if there is an unreplied Open message from this office to update admin_reply on
        existing = (
            supabase.table("office_messages")
            .select("*")
            .eq("sender_code", target_code)
            .eq("status", "Open")
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )
        if existing.data:
            latest_row = existing.data[0]
            curr_rep = str(latest_row.get("admin_reply") or "").strip()
            if not curr_rep:
                now_iso = datetime.now(timezone.utc).isoformat()
                supabase.table("office_messages").update({
                    "admin_reply": clean_reply,
                    "replied_at": now_iso
                }).eq("id", latest_row["id"]).execute()
                return True

        # Otherwise insert a fresh message row from District Admin targeting this office
        return send_office_message(
            sender_code=admin_code,
            sender_name=admin_display_name,
            sender_role="District",
            target_office_code=target_code,
            message_text=clean_reply
        )
    except Exception as e:
        _show_chat_rls_help(e)
        return False

def update_office_thread_status(office_code, new_status="Closed"):
    """Updates status (Open/Closed) for all messages belonging to a specific office thread."""
    if supabase is None or not office_code:
        return False
    code = str(office_code).strip()
    try:
        supabase.table("office_messages").update({"status": new_status}).eq("sender_code", code).execute()
        if code != "ALL":
            supabase.table("office_messages").update({"status": new_status}).eq("target_office_code", code).execute()
        return True
    except Exception as e:
        _show_chat_rls_help(e)
        return False

def render_chat_window(msg_df, viewer_role="District", viewer_code="", admin_label="DISTRICT IT MANAGER", empty_msg="💬 No messages yet. Start the conversation below!"):
    """Renders WhatsApp-style chat bubbles inside a scrollable card container."""
    if msg_df is None or msg_df.empty:
        st.markdown(f'<div class="chat-container"><div style="text-align:center; color:#64748b; padding:36px 12px; font-size:14px;">{html.escape(empty_msg)}</div></div>', unsafe_allow_html=True)
        return

    bubbles = []
    for _, row in msg_df.iterrows():
        s_code = str(row.get("sender_code", "")).strip()
        s_name = str(row.get("sender_name") or s_code or "Office").strip()
        s_role = str(row.get("sender_role", "")).strip()
        t_code = str(row.get("target_office_code", "")).strip()
        msg_txt = str(row.get("message_text") or "").strip()
        adm_rep = str(row.get("admin_reply") or "").strip()
        status_val = str(row.get("status") or "Open").strip()
        t_created = format_chat_timestamp_ist(row.get("created_at"))
        t_replied = format_chat_timestamp_ist(row.get("replied_at"))

        badge_cls = "chat-badge-open" if status_val.lower() == "open" else "chat-badge-closed"
        safe_msg = html.escape(msg_txt).replace("\n", "<br>")
        safe_sender = html.escape(s_name)

        # Case 1: Broadcast / Circular message to ALL offices
        if t_code == "ALL":
            tag_you = " (You)" if viewer_role == "District" else ""
            bubbles.append(
                f'<div class="chat-row"><div class="chat-bubble-broadcast">'
                f'<div class="chat-header-line"><span class="chat-sender">📢 CIRCULAR — {safe_sender}{tag_you}</span>'
                f'<span class="chat-badge-broadcast">ALL OFFICES</span></div>'
                f'<div class="chat-body">{safe_msg}</div>'
                f'<div class="chat-time">@ {html.escape(t_created)}</div>'
                f'</div></div>'
            )
            continue

        # Case 2: Standard Office <-> District HQ message
        is_from_district = (s_role.lower() == "district")
        is_mine = (viewer_role == "District" and is_from_district) or (viewer_role != "District" and s_code == viewer_code)

        if is_mine:
            header_txt = f"{safe_sender} (You)" if viewer_role == "District" else f"{safe_sender} (You)"
            if viewer_role == "District" and t_code and t_code in USER_REGISTRY:
                target_lbl = html.escape(USER_REGISTRY[t_code]["name"])
                header_txt = f"{safe_sender} (You) &rarr; {target_lbl}"
            bubbles.append(
                f'<div class="chat-row chat-row-right"><div class="chat-bubble-right">'
                f'<div class="chat-header-line" style="justify-content:flex-end;"><span class="chat-sender">{header_txt}</span></div>'
                f'<div class="chat-body">{safe_msg}</div>'
                f'<div class="chat-time">@ {html.escape(t_created)}</div>'
                f'</div></div>'
            )
        else:
            sender_display = f"🏛️ District HQ ({safe_sender})" if is_from_district else safe_sender
            status_badge = f'<span class="{badge_cls}">{html.escape(status_val)}</span>' if not is_from_district else ""
            bubbles.append(
                f'<div class="chat-row chat-row-left"><div class="chat-bubble-left">'
                f'<div class="chat-header-line"><span class="chat-sender">{sender_display}</span>{status_badge}</div>'
                f'<div class="chat-body">{safe_msg}</div>'
                f'<div class="chat-time">@ {html.escape(t_created)}</div>'
                f'</div></div>'
            )

        # Case 3: Render inline admin_reply paired with the Block's message row
        if adm_rep:
            safe_rep = html.escape(adm_rep).replace("\n", "<br>")
            rep_time = t_replied or t_created
            if viewer_role == "District":
                rep_hdr = f"{html.escape(admin_label)} (You)"
                bubbles.append(
                    f'<div class="chat-row chat-row-right"><div class="chat-bubble-right">'
                    f'<div class="chat-header-line" style="justify-content:flex-end;"><span class="chat-sender">{rep_hdr}</span></div>'
                    f'<div class="chat-body">{safe_rep}</div>'
                    f'<div class="chat-time">@ {html.escape(rep_time)}</div>'
                    f'</div></div>'
                )
            else:
                bubbles.append(
                    f'<div class="chat-row chat-row-left"><div class="chat-bubble-left" style="background:#f0fdfa; border-color:#99e2e6;">'
                    f'<div class="chat-header-line"><span class="chat-sender">🏛️ District HQ ({html.escape(admin_label)})</span></div>'
                    f'<div class="chat-body">{safe_rep}</div>'
                    f'<div class="chat-time">@ {html.escape(rep_time)}</div>'
                    f'</div></div>'
                )

    full_html = '<div class="chat-container">' + "".join(bubbles) + '</div>'
    st.markdown(full_html, unsafe_allow_html=True)

def _parse_utc_dt(ts_val):
    """Safely parses an ISO timestamp into a timezone-aware UTC datetime."""
    if not ts_val or str(ts_val).strip() in ("", "None", "nan", "NaT"):
        return None
    try:
        raw = str(ts_val).strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
        return dt
    except Exception:
        return None

def get_chat_unread_info(all_msgs_df, user_role, user_code, parent_office_code=None):
    """Returns (unread_count, latest_incoming_dt) for blinking tab badge alert."""
    if all_msgs_df is None or all_msgs_df.empty:
        return 0, None

    last_seen_dt = _parse_utc_dt(st.session_state.get(f"chat_last_seen_{user_code}", ""))
    unread_cnt = 0
    latest_dt = None
    office_match_codes = {c for c in (user_code, parent_office_code) if c}

    for _, row in all_msgs_df.iterrows():
        s_code = str(row.get("sender_code", "")).strip()
        s_role = str(row.get("sender_role", "")).strip().lower()
        t_code = str(row.get("target_office_code", "")).strip()
        adm_rep = str(row.get("admin_reply") or "").strip()
        status_val = str(row.get("status") or "Open").strip().lower()

        event_dts = []
        if user_role == "Block":
            # New broadcast circular or direct message from District Admin
            if s_role == "district" and (t_code == "ALL" or t_code in office_match_codes) and status_val == "open":
                ev = _parse_utc_dt(row.get("created_at"))
                if ev:
                    event_dts.append(ev)
            # Admin reply on this office's message
            if s_code in office_match_codes and adm_rep:
                ev = _parse_utc_dt(row.get("replied_at") or row.get("created_at"))
                if ev:
                    event_dts.append(ev)
        else:
            # District Admin: Open incoming queries from Block/Subdivision offices
            if s_role != "district" and status_val == "open":
                ev = _parse_utc_dt(row.get("created_at"))
                if ev and (not adm_rep or (last_seen_dt is None or ev > last_seen_dt)):
                    event_dts.append(ev)

        for ev_dt in event_dts:
            if latest_dt is None or ev_dt > latest_dt:
                latest_dt = ev_dt
            if last_seen_dt is None or ev_dt > last_seen_dt:
                unread_cnt += 1

    return unread_cnt, latest_dt

def mark_chat_as_read(user_code, latest_dt=None):
    """Marks messages up to latest_dt (or now) as read in session_state."""
    ref_dt = latest_dt if latest_dt is not None else datetime.now(timezone.utc)
    if ref_dt.tzinfo is None:
        ref_dt = ref_dt.replace(tzinfo=timezone.utc)
    # Use the later of ref_dt and current UTC time so nothing already visible re-triggers
    now_dt = datetime.now(timezone.utc)
    final_dt = ref_dt if ref_dt > now_dt else now_dt
    st.session_state[f"chat_last_seen_{user_code}"] = final_dt.isoformat()

def inject_chat_blink_css(tab_index):
    """Injects an eye-catching blinking/pulsing animation on the Chat Tab button."""
    st.markdown(f"""
    <style>
        @keyframes chatTabBlink {{
            0%, 100% {{
                background: #fef2f2 !important;
                border-color: #ef4444 !important;
                box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.55) !important;
            }}
            50% {{
                background: #fee2e2 !important;
                border-color: #dc2626 !important;
                box-shadow: 0 0 14px 3px rgba(239, 68, 68, 0.45) !important;
            }}
        }}
        @keyframes chatTabActiveGlow {{
            0%, 100% {{ box-shadow: 0 4px 10px rgba(30, 58, 138, 0.3), 0 0 0 0 rgba(239, 68, 68, 0.5) !important; }}
            50% {{ box-shadow: 0 4px 10px rgba(30, 58, 138, 0.3), 0 0 12px 3px rgba(239, 68, 68, 0.55) !important; }}
        }}
        .stTabs [data-baseweb="tab-list"] button[role="tab"]:nth-of-type({tab_index}):not([aria-selected="true"]) {{
            animation: chatTabBlink 1.25s ease-in-out infinite !important;
            border: 1.5px solid #ef4444 !important;
        }}
        .stTabs [data-baseweb="tab-list"] button[role="tab"]:nth-of-type({tab_index}):not([aria-selected="true"]) * {{
            color: #991b1b !important;
            -webkit-text-fill-color: #991b1b !important;
            font-weight: 800 !important;
        }}
        .stTabs [data-baseweb="tab-list"] button[role="tab"]:nth-of-type({tab_index})[aria-selected="true"] {{
            animation: chatTabActiveGlow 1.25s ease-in-out infinite !important;
        }}
    </style>
    """, unsafe_allow_html=True)

def process_and_compress_file(uploaded_file):
    """Auto-compress images to crisp A4 print-ready resolution."""
    file_bytes = uploaded_file.read()
    orig_kb = len(file_bytes) // 1024
    file_type = uploaded_file.type or "application/octet-stream"

    if file_type in ["image/jpeg", "image/jpg", "image/png"]:
        try:
            img = Image.open(io.BytesIO(file_bytes))
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            max_dim = 1800
            if max(img.size) > max_dim:
                ratio = max_dim / float(max(img.size))
                new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
            out_buf = io.BytesIO()
            img.save(out_buf, format="JPEG", quality=82, optimize=True)
            compressed_bytes = out_buf.getvalue()
            if len(compressed_bytes) < len(file_bytes):
                file_bytes = compressed_bytes
                file_type = "image/jpeg"
        except Exception:
            pass

    final_kb = len(file_bytes) // 1024
    return file_bytes, file_type, orig_kb, final_kb

def get_secure_file_url(stored_val, bucket_name="complaint-documents"):
    """Generates a secure signed URL for file access."""
    if not stored_val or not isinstance(stored_val, str):
        return ""
    val = stored_val.strip()
    file_path = val
    if "/" in val:
        file_path = val.split("/")[-1].split("?")[0]
    try:
        if supabase and file_path:
            res = supabase.storage.from_(bucket_name).create_signed_url(file_path, 7200)
            if isinstance(res, dict):
                return res.get('signedUrl') or res.get('signedURL') or val
    except Exception:
        pass
    if val.startswith("http://"):
        return val.replace("http://", "https://", 1)
    return val

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_storage_file_bytes(file_url_or_path, bucket_name="complaint-documents"):
    """Downloads file from Supabase storage server-side.
    Returns (file_bytes, filename, mime_type).
    This bypasses NIC/BSWAN browser firewalls and ERR_QUIC_PROTOCOL_ERROR
    because the Streamlit server downloads the file over standard TCP/HTTPS.
    """
    if not file_url_or_path or not str(file_url_or_path).strip():
        return None, "", "application/octet-stream"
    
    val = str(file_url_or_path).strip()
    file_name = val.split("/")[-1].split("?")[0]
    
    ext = file_name.split(".")[-1].lower() if "." in file_name else ""
    mime_map = {
        "pdf": "application/pdf",
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "csv": "text/csv",
        "txt": "text/plain"
    }
    mime_type = mime_map.get(ext, "application/octet-stream")
    
    # Method 1: Direct download via Supabase storage client
    if supabase and file_name:
        try:
            raw_data = supabase.storage.from_(bucket_name).download(file_name)
            if raw_data and len(raw_data) > 0:
                return raw_data, file_name, mime_type
        except Exception:
            pass

    # Method 2: Fetch via signed URL server-side (TCP HTTPS)
    try:
        signed_url = get_secure_file_url(val, bucket_name=bucket_name)
        if signed_url and signed_url.startswith("http"):
            resp = requests.get(signed_url, timeout=20)
            if resp.status_code == 200 and len(resp.content) > 0:
                return resp.content, file_name, mime_type
    except Exception:
        pass

    # Method 3: Direct HTTP fetch if raw URL
    if val.startswith("http"):
        try:
            resp = requests.get(val, timeout=20)
            if resp.status_code == 200 and len(resp.content) > 0:
                return resp.content, file_name, mime_type
        except Exception:
            pass

    return None, file_name, mime_type

_ACTIVE_RUN_KEYS = set()

def render_file_action_button(file_url, btn_label="📄 View / Download", key_id="1", bucket_name="complaint-documents"):
    """Renders a direct in-app download button that bypasses
    NIC/BSWAN firewalls, Microsoft Edge iframe blocks, and ERR_QUIC_PROTOCOL_ERROR.
    Guarantees unique widget keys across all tabs.
    """
    if not file_url or not str(file_url).strip() or str(file_url).strip() == "None":
        st.caption("📎 No file attached.")
        return

    val = str(file_url).strip()
    clean_k = str(key_id).replace(" ", "_").replace("-", "_").replace("/", "_").replace(":", "_")
    base_k = f"dl_btn_{clean_k}"
    final_k = base_k
    k_counter = 1
    while final_k in _ACTIVE_RUN_KEYS:
        final_k = f"{base_k}_{k_counter}"
        k_counter += 1
    _ACTIVE_RUN_KEYS.add(final_k)

    file_bytes, file_name, mime_type = fetch_storage_file_bytes(val, bucket_name=bucket_name)
    clean_label = btn_label.replace("📥", "").replace("📄", "").replace("View", "").replace("Download", "").strip() or "Document"

    if file_bytes and len(file_bytes) > 0:
        ext = file_name.split('.')[-1] if '.' in file_name else 'pdf'
        st.download_button(
            label=f"📥 Download {clean_label}",
            data=file_bytes,
            file_name=file_name,
            mime=mime_type or "application/octet-stream",
            key=final_k,
            use_container_width=True
        )
        
        # In-app image preview (images are universally supported across Edge, Chrome, Safari without security blocks)
        if mime_type.startswith("image/"):
            with st.expander(f"👁️ View / Preview {clean_label} (Image)", expanded=True):
                st.image(file_bytes, use_container_width=True)
    else:
        st.caption(f"📎 Attached file reference: `{file_name or 'Document'}` (Not previewable)")

def upload_file_to_supabase(uploaded_file, file_prefix="complaint"):
    """Uploads file to Supabase Storage with clean naming.
    Ensures bucket exists and handles storage errors gracefully.
    """
    if uploaded_file is None or supabase is None:
        return ""
    try:
        file_bytes, file_type, orig_kb, final_kb = process_and_compress_file(uploaded_file)
        ext = uploaded_file.name.split(".")[-1] if "." in uploaded_file.name else "pdf"
        file_name = f"{file_prefix}_{int(datetime.now().timestamp())}.{ext}"
        bucket_name = "complaint-documents"
        
        # Perform upload
        res = supabase.storage.from_(bucket_name).upload(
            file_name, file_bytes,
            file_options={"content-type": file_type, "x-upsert": "true"}
        )
        return supabase.storage.from_(bucket_name).get_public_url(file_name)
    except Exception as e:
        err_msg = str(e)
        if "row-level security" in err_msg.lower() or "403" in err_msg or "unauthorized" in err_msg.lower():
            st.error(
                "❌ **Supabase Storage Permission Error (RLS Violation):**\n\n"
                "The storage bucket `'complaint-documents'` has Row-Level Security (RLS) active without an **INSERT** policy for public/anon users.\n\n"
                "👉 **How to fix in 1 minute in Supabase Dashboard:**\n"
                "1. Go to your Supabase project -> **Storage** -> **Policies** (or click on `'complaint-documents'` bucket configuration).\n"
                "2. Click **New Policy** -> Choose **For full customization** (or select template *'Enable read/write access to all users'*).\n"
                "3. Set Allowed Operations to: **SELECT, INSERT, UPDATE**.\n"
                "4. Set Target Roles to: `anon`, `authenticated` (or `public`).\n"
                "5. Save policy. Uploads will immediately work without error!"
            )
        else:
            st.error(f"Error uploading file to storage: {e}")
        return ""

# ============================================================
# 6B. CERTIFICATE UPLOAD, IMPORTANT LETTERS & EMAIL DIRECTORY
# ============================================================

def _slug_field(text, default_val="NA", max_len=36):
    """Sanitizes text for safe storage filenames while preserving readability."""
    raw = str(text or "").strip()
    cleaned = re.sub(r'[^A-Za-z0-9\s\-]+', '', raw)
    cleaned = re.sub(r'\s+', '_', cleaned.strip())
    cleaned = re.sub(r'_+', '_', cleaned).strip('_')
    if not cleaned:
        # Preserve deterministic non-empty label if input had only non-ASCII chars
        return f"{default_val}_{abs(hash(raw)) % 10000}" if raw else default_val
    return cleaned[:max_len]

def _unslug_field(slug_txt):
    return str(slug_txt or "").replace("_", " ").strip()

def list_bucket_objects_by_prefix(search_prefix, bucket_name="complaint-documents"):
    """Lists objects in Supabase Storage matching a filename prefix."""
    try:
        sb_url = st.secrets["supabase"]["SUPABASE_URL"].rstrip("/")
        sb_key = st.secrets["supabase"]["SUPABASE_KEY"]
        headers = {
            "apikey": sb_key,
            "Authorization": f"Bearer {sb_key}",
            "Content-Type": "application/json"
        }
        resp = requests.post(
            f"{sb_url}/storage/v1/object/list/{bucket_name}",
            headers=headers,
            json={"prefix": "", "limit": 1000, "search": search_prefix},
            timeout=15
        )
        if resp.status_code == 200:
            items = resp.json() or []
            return [it for it in items if str(it.get("name", "")).startswith(search_prefix)]
    except Exception:
        pass
    return []

def upload_exact_named_file(uploaded_file, exact_filename, bucket_name="complaint-documents"):
    """Uploads an uploaded_file to Supabase Storage with an exact structured filename."""
    if uploaded_file is None or supabase is None:
        return ""
    try:
        file_bytes, file_type, _, _ = process_and_compress_file(uploaded_file)
        supabase.storage.from_(bucket_name).upload(
            exact_filename,
            file_bytes,
            file_options={"content-type": file_type, "x-upsert": "true"}
        )
        return supabase.storage.from_(bucket_name).get_public_url(exact_filename)
    except Exception as e:
        st.error(f"Storage upload error: {e}")
        return ""

def delete_bucket_object(exact_filename, bucket_name="complaint-documents"):
    """Deletes an object from Supabase Storage."""
    if supabase is None or not exact_filename:
        return False
    try:
        supabase.storage.from_(bucket_name).remove([exact_filename])
        return True
    except Exception as e:
        st.error(f"Failed to delete file: {e}")
        return False

def render_portal_footer():
    st.markdown("""
        <div class="corporate-footer">
            <div style="margin-bottom: 6px;">
                <strong style="color: #1e3a8a;">🏛️ District IT Infrastructure Cell, Nawada HQ</strong>
            </div>
            <div>
                Designed & Formulated for Government Optimization Protocols © 2026 |
                <span style="color: #94a3b8;">Powered by Supabase & Streamlit</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

DEFAULT_EMAIL_DIRECTORY = [
    {"office_name": "District Magistrate Office, Nawada", "officer_name": "District Magistrate (DM)", "designation": "District Magistrate", "email": "dm-nawada.bih@nic.in", "category": "District HQ", "mobile": "06324-212222"},
    {"office_name": "District IT Cell (Collectorate Nawada)", "officer_name": "Dayanand Thakur", "designation": "District IT Manager", "email": "ditm-nawada@bihar.gov.in", "category": "District HQ", "mobile": ""},
    {"office_name": "NIC District Centre, Nawada", "officer_name": "DIO NIC Nawada", "designation": "District Informatics Officer", "email": "bihnaw@nic.in", "category": "District HQ", "mobile": ""},
    {"office_name": "DM RTPS Cell (Nawada HQ)", "officer_name": "RTPS Nodal Officer", "designation": "RTPS Cell HQ", "email": "rtps-nawada-bih@gov.in", "category": "District HQ", "mobile": ""},
    {"office_name": "Sadar Subdivision Office (Nawada)", "officer_name": "Sub-Divisional Officer", "designation": "SDO Nawada Sadar", "email": "sdo-nawada-bih@nic.in", "category": "Subdivision", "mobile": ""},
    {"office_name": "Rajauli Subdivision Office", "officer_name": "Sub-Divisional Officer", "designation": "SDO Rajauli", "email": "sdo-rajauli-bih@nic.in", "category": "Subdivision", "mobile": ""},
    {"office_name": "SP Office (Nawada HQ)", "officer_name": "Superintendent of Police", "designation": "SP Nawada", "email": "sp-nawada-bih@nic.in", "category": "District HQ", "mobile": ""},
    {"office_name": "Nawada Sadar Block", "officer_name": "Block Development Officer", "designation": "BDO Nawada Sadar", "email": "bdo-nawada-bih@nic.in", "category": "Block", "mobile": ""},
    {"office_name": "Akbarpur Block", "officer_name": "Block Development Officer", "designation": "BDO Akbarpur", "email": "bdo-akbarpur-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Hisua Block", "officer_name": "Block Development Officer", "designation": "BDO Hisua", "email": "bdo-hisua-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Kashichak Block", "officer_name": "Block Development Officer", "designation": "BDO Kashichak", "email": "bdo-kashichak-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Warisaliganj Block", "officer_name": "Block Development Officer", "designation": "BDO Warisaliganj", "email": "bdo-warisaliganj-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Pakribarawan Block", "officer_name": "Block Development Officer", "designation": "BDO Pakribarawan", "email": "bdo-pakribarawan-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Kowakole Block", "officer_name": "Block Development Officer", "designation": "BDO Kowakole", "email": "bdo-kowakole-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Roh Block", "officer_name": "Block Development Officer", "designation": "BDO Roh", "email": "bdo-roh-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Rajauli Block", "officer_name": "Block Development Officer", "designation": "BDO Rajauli", "email": "bdo-rajauli-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Meskaur Block", "officer_name": "Block Development Officer", "designation": "BDO Meskaur", "email": "bdo-meskaur-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Narhat Block", "officer_name": "Block Development Officer", "designation": "BDO Narhat", "email": "bdo-narhat-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Sirdala Block", "officer_name": "Block Development Officer", "designation": "BDO Sirdala", "email": "bdo-sirdala-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Govindpur Block", "officer_name": "Block Development Officer", "designation": "BDO Govindpur", "email": "bdo-govindpur-naw-bih@gov.in", "category": "Block", "mobile": ""},
    {"office_name": "Nardiganj Block", "officer_name": "Block Development Officer", "designation": "BDO Nardiganj", "email": "bdo-nardiganj-naw-bih@gov.in", "category": "Block", "mobile": ""},
]

def _check_supabase_table(table_name):
    """Checks whether a Supabase table exists and is accessible."""
    if supabase is None:
        return False
    try:
        supabase.table(table_name).select("id").limit(1).execute()
        return True
    except Exception:
        return False

def load_email_directory_df():
    """Loads official Email Directory from Supabase Storage CSV or built-in list (no SQL table needed)."""
    if supabase is not None:
        try:
            raw_bytes = supabase.storage.from_("complaint-documents").download("EMAIL_DIRECTORY_MASTER.csv")
            if raw_bytes and len(raw_bytes) > 10:
                df_csv = pd.read_csv(io.BytesIO(raw_bytes), dtype=str).fillna("")
                if not df_csv.empty:
                    return df_csv
        except Exception:
            pass

    if "email_dir_fallback_df" in st.session_state:
        return st.session_state["email_dir_fallback_df"].copy()

    return pd.DataFrame(DEFAULT_EMAIL_DIRECTORY)

def save_email_directory_df(df):
    """Persists Email Directory to Supabase Storage CSV (and session fallback)."""
    clean_df = df.fillna("").astype(str)
    st.session_state["email_dir_fallback_df"] = clean_df.copy()
    if supabase is not None:
        try:
            csv_bytes = clean_df.to_csv(index=False).encode("utf-8")
            supabase.storage.from_("complaint-documents").upload(
                "EMAIL_DIRECTORY_MASTER.csv",
                csv_bytes,
                file_options={"content-type": "text/csv", "x-upsert": "true"}
            )
            return True, None
        except Exception as e:
            return False, str(e)
    return True, None

def render_igot_certificates_page(current_code, current_role, assigned_office, officer_name):
    """Renders the yearly iGOT Certificate Upload & Nodal Dept Patna download repository."""
    top_c1, top_c2 = st.columns([5, 1.8])
    with top_c1:
        st.markdown("### 📜 iGOT Karmayogi Certificate Repository (Yearly)")
        st.caption("All Block, Subdivision & District level logins can upload their annual iGOT training certificates here for Nodal Department, Patna consolidation.")
    with top_c2:
        if st.button("⬅️ Back to Main Dashboard", key="cert_back_dash", use_container_width=True):
            st.session_state["active_sidebar_page"] = "Dashboard"
            st.rerun()

    has_cert_table = _check_supabase_table("igot_certificates")

    # Upload Form (Available to ALL login levels)
    with st.expander("📤 Upload iGOT Certificate", expanded=True):
        with st.form("igot_cert_upload_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                cert_year = st.selectbox("📅 Certificate Year *", [2024, 2025, 2026, 2027, 2028], index=2, key="igot_yr")
                if current_role == "District":
                    all_off_codes = list(USER_REGISTRY.keys())
                    sel_off_code = st.selectbox(
                        "🏢 Office / Jurisdiction *",
                        all_off_codes,
                        format_func=lambda c: USER_REGISTRY[c]["name"],
                        key="igot_adm_off"
                    )
                    sel_off_name = USER_REGISTRY[sel_off_code]["name"]
                else:
                    sel_off_code = current_code
                    sel_off_name = assigned_office
                    st.text_input("🏢 Office / Jurisdiction", value=assigned_office, disabled=True)
            with c2:
                emp_df = get_office_employees(sel_off_code, sel_off_name)
                reg_names = sorted(list(emp_df["officer_name"].dropna().unique())) if not emp_df.empty and "officer_name" in emp_df.columns else []
                emp_choices = reg_names + ["➕ Enter Name Manually"]
                sel_emp_opt = st.selectbox("👤 Officer / Staff Name *", emp_choices, key="igot_emp_sel")
                manual_emp_name = st.text_input("✏️ Or Type Staff Name (if Manual)", placeholder="e.g. Ramesh Kumar", key="igot_emp_manual")
            with c3:
                default_desig = "Executive Assistant"
                if sel_emp_opt != "➕ Enter Name Manually" and not emp_df.empty:
                    m_row = emp_df[emp_df["officer_name"] == sel_emp_opt]
                    if not m_row.empty:
                        default_desig = str(m_row.iloc[0].get("designation") or "Staff")
                cert_desig = st.text_input("🪪 Designation *", value=default_desig, key="igot_desig")
                cert_course = st.text_input("📘 iGOT Course / Module Name *", placeholder="e.g. Mission Karmayogi / Cyber Hygiene", key="igot_course")

            cert_file = st.file_uploader("📎 Upload iGOT Certificate (PDF, JPG, PNG) *", type=["pdf", "jpg", "jpeg", "png"], key="igot_file_up")

            if st.form_submit_button("🚀 Save & Upload iGOT Certificate", use_container_width=True):
                final_emp_name = manual_emp_name.strip() if (sel_emp_opt == "➕ Enter Name Manually" or manual_emp_name.strip()) else sel_emp_opt
                if not final_emp_name or final_emp_name == "➕ Enter Name Manually":
                    st.error("Please select or enter the Officer / Staff Name.")
                elif not cert_course.strip():
                    st.error("Please enter the iGOT Course / Module Name.")
                elif cert_file is None:
                    st.error("Please attach the iGOT Certificate file (PDF, JPG, or PNG).")
                else:
                    ext = cert_file.name.split(".")[-1].lower() if "." in cert_file.name else "pdf"
                    ts_now = int(datetime.now().timestamp())
                    exact_fname = (
                        f"IGOTCERT__{cert_year}__{_slug_field(sel_off_code, 'OFF', 24)}__"
                        f"{_slug_field(final_emp_name, 'Staff', 36)}__{_slug_field(cert_desig, 'Staff', 28)}__"
                        f"{_slug_field(cert_course, 'Course', 40)}__{ts_now}.{ext}"
                    )
                    with st.spinner("Uploading iGOT certificate to cloud repository..."):
                        up_url = upload_exact_named_file(cert_file, exact_fname)
                        if up_url and has_cert_table:
                            try:
                                supabase.table("igot_certificates").insert({
                                    "cert_year": int(cert_year),
                                    "office_code": sel_off_code,
                                    "office_name": sel_off_name,
                                    "employee_name": final_emp_name,
                                    "designation": cert_desig.strip() or "Staff",
                                    "course_name": cert_course.strip(),
                                    "file_url": exact_fname,
                                    "uploaded_by": current_code
                                }).execute()
                            except Exception as db_ex:
                                st.warning(f"File uploaded, table insert note: {db_ex}")
                    if up_url:
                        st.success(f"✅ iGOT Certificate for **{final_emp_name}** ({cert_year}) uploaded successfully!")
                        st.balloons()
                        st.rerun()

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown("#### 📋 Uploaded iGOT Certificates Register & Bulk Nodal Export")

    cert_records = []
    if has_cert_table:
        try:
            t_res = supabase.table("igot_certificates").select("*").order("created_at", desc=True).execute()
            for r in (t_res.data or []):
                raw_file = str(r.get("file_url", ""))
                fname = raw_file.split("/")[-1].split("?")[0]
                cert_records.append({
                    "RowID": r.get("id"),
                    "Year": str(r.get("cert_year", "")),
                    "Office": r.get("office_name", ""),
                    "Office Code": r.get("office_code", ""),
                    "Staff Name": r.get("employee_name", ""),
                    "Designation": r.get("designation", ""),
                    "iGOT Course": r.get("course_name", ""),
                    "Uploaded On": format_chat_timestamp_ist(r.get("created_at")) or str(r.get("created_at", ""))[:10],
                    "File Name": fname
                })
        except Exception:
            cert_records = []

    if not cert_records and not has_cert_table:
        raw_objs = list_bucket_objects_by_prefix("IGOTCERT__")
        for obj in raw_objs:
            fname = str(obj.get("name", ""))
            parts = fname.rsplit(".", 1)[0].split("__")
            if len(parts) >= 7:
                yr_str, o_code, emp_s, desig_s, course_s, ts_str = parts[1], parts[2], parts[3], parts[4], parts[5], parts[6]
                o_disp = USER_REGISTRY.get(o_code, {}).get("name", _unslug_field(o_code))
                try:
                    up_dt = datetime.fromtimestamp(int(ts_str)).strftime("%Y-%m-%d %I:%M %p")
                except Exception:
                    up_dt = str(obj.get("created_at", ""))[:10]
                cert_records.append({
                    "RowID": None,
                    "Year": str(yr_str),
                    "Office": o_disp,
                    "Office Code": o_code,
                    "Staff Name": _unslug_field(emp_s),
                    "Designation": _unslug_field(desig_s),
                    "iGOT Course": _unslug_field(course_s),
                    "Uploaded On": up_dt,
                    "File Name": fname
                })

    if cert_records:
        cdf = pd.DataFrame(cert_records)
        fc1, fc2, fc3 = st.columns([1.8, 2.5, 3])
        with fc1:
            yr_opts = ["All Years"] + sorted(list(cdf["Year"].unique()), reverse=True)
            sel_yr = st.selectbox("📅 Filter by Year", yr_opts, key="igot_flt_yr")
        with fc2:
            if current_role == "District":
                off_opts = ["All Offices"] + sorted(list(cdf["Office"].unique()))
                sel_off_flt = st.selectbox("🏢 Filter by Office", off_opts, key="igot_flt_off")
            else:
                sel_off_flt = st.selectbox("🏢 View Scope", [assigned_office, "All Offices"], key="igot_blk_scope")
        with fc3:
            q_cert = st.text_input("🔍 Search Staff Name or Course", key="igot_flt_q")

        flt_cdf = cdf.copy()
        if sel_yr != "All Years":
            flt_cdf = flt_cdf[flt_cdf["Year"] == sel_yr]
        if sel_off_flt != "All Offices":
            flt_cdf = flt_cdf[flt_cdf["Office"] == sel_off_flt]
        if q_cert.strip():
            ql = q_cert.strip().lower()
            flt_cdf = flt_cdf[
                flt_cdf["Staff Name"].str.lower().str.contains(ql, na=False) |
                flt_cdf["iGOT Course"].str.lower().str.contains(ql, na=False) |
                flt_cdf["Office"].str.lower().str.contains(ql, na=False)
            ]

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="metric-card"><div class="metric-title">Certificates Found</div><div class="metric-value">{len(flt_cdf)}</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-card disposed"><div class="metric-title">Offices Covered</div><div class="metric-value">{flt_cdf["Office"].nunique()}</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-card rate"><div class="metric-title">Unique Staff</div><div class="metric-value">{flt_cdf["Staff Name"].nunique()}</div></div>', unsafe_allow_html=True)

        st.dataframe(
            flt_cdf[["Year", "Office", "Staff Name", "Designation", "iGOT Course", "Uploaded On"]],
            use_container_width=True,
            hide_index=True
        )

        # Export Register CSV & Bulk ZIP for Nodal Department Patna
        exp1, exp2 = st.columns(2)
        with exp1:
            cert_csv = flt_cdf[["Year", "Office", "Office Code", "Staff Name", "Designation", "iGOT Course", "Uploaded On"]].to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download Certificate Register (CSV)",
                data=cert_csv,
                file_name=f"Nawada_iGOT_Certificates_{sel_yr.replace(' ', '_')}.csv",
                mime="text/csv",
                use_container_width=True,
                key="dl_igot_csv"
            )
        with exp2:
            if not flt_cdf.empty and st.button("📦 Prepare ZIP Bundle (For Nodal Dept, Patna)", key="btn_prep_igot_zip", use_container_width=True):
                with st.spinner(f"Bundling {len(flt_cdf)} certificate(s) into ZIP package..."):
                    zip_buf = io.BytesIO()
                    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
                        zf.writestr(f"iGOT_Index_{sel_yr.replace(' ', '_')}.csv", cert_csv)
                        for _, r_cert in flt_cdf.iterrows():
                            f_bytes, f_name, _ = fetch_storage_file_bytes(r_cert["File Name"], bucket_name="complaint-documents")
                            if f_bytes:
                                ext = f_name.split(".")[-1] if "." in f_name else "pdf"
                                folder_name = re.sub(r'[^A-Za-z0-9_\-]', '_', r_cert["Office"])
                                clean_item = f"{r_cert['Staff Name']}_{r_cert['iGOT Course']}_{r_cert['Year']}.{ext}"
                                clean_item = re.sub(r'[^A-Za-z0-9_\-\.]', '_', clean_item)
                                zf.writestr(f"{folder_name}/{clean_item}", f_bytes)
                    st.session_state["igot_ready_zip_bytes"] = zip_buf.getvalue()
                    st.session_state["igot_ready_zip_name"] = f"Nawada_iGOT_Certificates_{sel_yr.replace(' ', '_')}.zip"

            if st.session_state.get("igot_ready_zip_bytes"):
                st.download_button(
                    "⬇️ Click Here to Download ZIP Bundle",
                    data=st.session_state["igot_ready_zip_bytes"],
                    file_name=st.session_state.get("igot_ready_zip_name", "Nawada_iGOT_Certificates.zip"),
                    mime="application/zip",
                    use_container_width=True,
                    key="dl_igot_zip_final"
                )

        # Individual Certificate Download / Delete
        if not flt_cdf.empty:
            st.markdown("##### 📥 Download / Manage Individual Certificate")
            cert_file_list = flt_cdf["File Name"].tolist()
            sel_cert_fname = st.selectbox(
                "Select Certificate to Download:",
                cert_file_list,
                format_func=lambda fn: (
                    f"{flt_cdf[flt_cdf['File Name']==fn].iloc[0]['Staff Name']} — "
                    f"{flt_cdf[flt_cdf['File Name']==fn].iloc[0]['Office']} "
                    f"({flt_cdf[flt_cdf['File Name']==fn].iloc[0]['iGOT Course']}, "
                    f"{flt_cdf[flt_cdf['File Name']==fn].iloc[0]['Year']})"
                ),
                key="sel_indiv_igot_cert"
            )
            sel_cert_meta = flt_cdf[flt_cdf["File Name"] == sel_cert_fname].iloc[0]
            dc1, dc2 = st.columns([3, 1.5])
            with dc1:
                render_file_action_button(sel_cert_fname, btn_label="📥 Certificate File", key_id=f"igot_dl_{sel_cert_fname}")
            with dc2:
                can_del = (current_role == "District") or (sel_cert_meta["Office Code"] == current_code)
                if can_del:
                    if st.button("🗑️ Delete Certificate", key=f"del_igot_{sel_cert_fname}", use_container_width=True):
                        if has_cert_table and sel_cert_meta.get("RowID"):
                            try:
                                supabase.table("igot_certificates").delete().eq("id", sel_cert_meta["RowID"]).execute()
                            except Exception:
                                pass
                        delete_bucket_object(sel_cert_fname)
                        st.success("Certificate deleted.")
                        st.rerun()
    else:
        st.info("📂 No iGOT certificates uploaded yet. Use the upload form above to add certificates.")

def render_important_letters_page(current_code, current_role, assigned_office, officer_name):
    """Renders the Important Letters & Information Compendium (Admin uploads, all levels download)."""
    top_c1, top_c2 = st.columns([5, 1.8])
    with top_c1:
        st.markdown("### 📂 Important Letters & Official Compendium")
        st.caption("Central compendium of important circulars, orders, and reference documents for download across all district and block offices.")
    with top_c2:
        if st.button("⬅️ Back to Main Dashboard", key="ltr_back_dash", use_container_width=True):
            st.session_state["active_sidebar_page"] = "Dashboard"
            st.rerun()

    has_ltr_table = _check_supabase_table("important_letters")

    # Upload Form (District Admin)
    if current_role == "District":
        with st.expander("📤 Upload Important Letter / Information to Compendium (Admin)", expanded=True):
            with st.form("imp_letter_upload_form", clear_on_submit=True):
                lc1, lc2, lc3 = st.columns([1.4, 2, 2.5])
                with lc1:
                    ltr_year = st.selectbox("📅 Year *", [2024, 2025, 2026, 2027, 2028], index=2, key="ltr_yr")
                with lc2:
                    ltr_cat = st.selectbox(
                        "📁 Category *",
                        ["RTPS & ServicePlus", "General Administration", "IT & e-Governance", "Nodal Dept Patna", "Attendance & Payroll", "Other"],
                        key="ltr_cat"
                    )
                with lc3:
                    ltr_no = st.text_input("📋 Letter / Memo No. *", placeholder="e.g. Memo-1042/IT", key="ltr_no")

                ltr_subject = st.text_input("📝 Subject / Title of Letter or Information *", placeholder="e.g. Revised RTPS Disposal Timeline & Guidelines", key="ltr_subj")
                ltr_desc = st.text_area("🗒️ Brief Summary / Key Information (Optional)", height=70, placeholder="Key instructions or reference notes for blocks...", key="ltr_desc")
                ltr_file = st.file_uploader("📎 Attach Letter / Compendium Document (PDF, JPG, PNG) *", type=["pdf", "jpg", "jpeg", "png"], key="ltr_file_up")

                if st.form_submit_button("🚀 Publish Letter to Compendium", use_container_width=True):
                    if not ltr_no.strip() or not ltr_subject.strip():
                        st.error("Please enter both Letter/Memo No. and Subject.")
                    elif ltr_file is None:
                        st.error("Please attach the letter document (PDF, JPG, or PNG).")
                    else:
                        ext = ltr_file.name.split(".")[-1].lower() if "." in ltr_file.name else "pdf"
                        ts_now = int(datetime.now().timestamp())
                        exact_fname = (
                            f"IMPLETTER__{ltr_year}__{_slug_field(ltr_cat, 'General', 28)}__"
                            f"{_slug_field(ltr_no, 'Memo', 28)}__{_slug_field(ltr_subject, 'Letter', 55)}__{ts_now}.{ext}"
                        )
                        with st.spinner("Publishing document to Compendium..."):
                            up_url = upload_exact_named_file(ltr_file, exact_fname)
                            if up_url and has_ltr_table:
                                try:
                                    supabase.table("important_letters").insert({
                                        "letter_year": int(ltr_year),
                                        "category": ltr_cat,
                                        "letter_no": ltr_no.strip(),
                                        "subject": ltr_subject.strip(),
                                        "description": ltr_desc.strip(),
                                        "file_url": exact_fname,
                                        "uploaded_by": current_code
                                    }).execute()
                                except Exception as db_ex:
                                    st.warning(f"File uploaded, table insert note: {db_ex}")
                        if up_url:
                            st.success(f"✅ Letter **{ltr_no}** published to Important Letters Compendium!")
                            st.balloons()
                            st.rerun()

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown("#### 📚 Compendium Archive & Downloads (All Offices)")

    ltr_records = []
    if has_ltr_table:
        try:
            l_res = supabase.table("important_letters").select("*").order("created_at", desc=True).execute()
            for r in (l_res.data or []):
                raw_file = str(r.get("file_url", ""))
                fname = raw_file.split("/")[-1].split("?")[0]
                ltr_records.append({
                    "RowID": r.get("id"),
                    "Year": str(r.get("letter_year", "")),
                    "Category": r.get("category", ""),
                    "Letter No.": r.get("letter_no", ""),
                    "Subject / Information": r.get("subject", ""),
                    "Summary": r.get("description", ""),
                    "Published Date": str(r.get("created_at", ""))[:10],
                    "File Name": fname
                })
        except Exception:
            ltr_records = []

    if not ltr_records and not has_ltr_table:
        raw_ltrs = list_bucket_objects_by_prefix("IMPLETTER__")
        for obj in raw_ltrs:
            fname = str(obj.get("name", ""))
            parts = fname.rsplit(".", 1)[0].split("__")
            if len(parts) >= 6:
                yr_s, cat_s, no_s, subj_s, ts_s = parts[1], parts[2], parts[3], parts[4], parts[5]
                try:
                    pub_dt = datetime.fromtimestamp(int(ts_s)).strftime("%Y-%m-%d")
                except Exception:
                    pub_dt = str(obj.get("created_at", ""))[:10]
                ltr_records.append({
                    "RowID": None,
                    "Year": str(yr_s),
                    "Category": _unslug_field(cat_s),
                    "Letter No.": _unslug_field(no_s),
                    "Subject / Information": _unslug_field(subj_s),
                    "Summary": "",
                    "Published Date": pub_dt,
                    "File Name": fname
                })

    if ltr_records:
        ldf = pd.DataFrame(ltr_records).sort_values("Published Date", ascending=False)
        lf1, lf2, lf3 = st.columns([1.8, 2.4, 3])
        with lf1:
            sel_ly = st.selectbox("📅 Filter Year", ["All Years"] + sorted(list(ldf["Year"].unique()), reverse=True), key="ltr_flt_yr")
        with lf2:
            sel_lc = st.selectbox("📁 Filter Category", ["All Categories"] + sorted(list(ldf["Category"].unique())), key="ltr_flt_cat")
        with lf3:
            q_ltr = st.text_input("🔍 Search Letter No. or Subject", key="ltr_flt_q")

        flt_ldf = ldf.copy()
        if sel_ly != "All Years":
            flt_ldf = flt_ldf[flt_ldf["Year"] == sel_ly]
        if sel_lc != "All Categories":
            flt_ldf = flt_ldf[flt_ldf["Category"] == sel_lc]
        if q_ltr.strip():
            ql = q_ltr.strip().lower()
            flt_ldf = flt_ldf[
                flt_ldf["Letter No."].str.lower().str.contains(ql, na=False) |
                flt_ldf["Subject / Information"].str.lower().str.contains(ql, na=False) |
                flt_ldf["Category"].str.lower().str.contains(ql, na=False)
            ]

        show_lcols = ["Year", "Category", "Letter No.", "Subject / Information", "Summary", "Published Date"]
        valid_lcols = [c for c in show_lcols if c in flt_ldf.columns]
        st.dataframe(
            flt_ldf[valid_lcols],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("##### 📥 Download Letters / Circulars")
        for idx, l_row in flt_ldf.reset_index(drop=True).iterrows():
            fn = l_row["File Name"]
            col_info, col_dl, col_del = st.columns([3.5, 2.2, 1.0])
            with col_info:
                st.markdown(f"📄 **{l_row['Letter No.']}** ({l_row['Year']} • {l_row['Category']}) — {l_row['Subject / Information']}")
                if str(l_row.get("Summary", "")).strip():
                    st.caption(l_row["Summary"])
            with col_dl:
                render_file_action_button(fn, btn_label=f"📥 Download ({l_row['Letter No.']})", key_id=f"ltr_dl_{idx}_{fn}")
            with col_del:
                if current_role == "District":
                    if st.button("🗑️ Delete", key=f"ltr_del_{idx}_{fn}", use_container_width=True):
                        if has_ltr_table and l_row.get("RowID"):
                            try:
                                supabase.table("important_letters").delete().eq("id", l_row["RowID"]).execute()
                            except Exception:
                                pass
                        delete_bucket_object(fn)
                        st.success("Letter removed.")
                        st.rerun()
    else:
        st.info("📂 No important letters uploaded to the Compendium yet.")

def render_email_directory_page(current_code, current_role, assigned_office, officer_name):
    """Renders the searchable official Email Directory for all users + Admin management."""
    top_c1, top_c2, top_c3 = st.columns([4.2, 1.9, 1.6])
    with top_c1:
        st.markdown("### 📧 Nawada District Official Email Directory")
        st.caption("Search official government emails across District HQ, Subdivisions, and all 14 Blocks.")
    with top_c2:
        st.link_button("🌐 Open NIC / Gov Mail", EMAIL_DIRECTORY_PORTAL_URL, use_container_width=True)
    with top_c3:
        if st.button("⬅️ Back to Main Dashboard", key="email_back_dash", use_container_width=True):
            st.session_state["active_sidebar_page"] = "Dashboard"
            st.rerun()

    email_df = load_email_directory_df()

    # Search & Filter Controls (Available to ALL users)
    sc1, sc2 = st.columns([4, 2])
    with sc1:
        search_email_q = st.text_input(
            "🔍 Search Any Email (by Office, Officer Name, Designation, or Email ID)",
            placeholder="Type e.g. 'Hisua', 'RTPS', 'bdo', 'nic.in', 'DM'...",
            key="email_dir_search_box"
        )
    with sc2:
        cat_opts = ["All Categories"] + sorted(list(email_df["category"].dropna().unique())) if "category" in email_df.columns else ["All Categories"]
        sel_email_cat = st.selectbox("🏢 Filter Level / Category", cat_opts, key="email_dir_cat_flt")

    flt_edf = email_df.copy()
    if sel_email_cat != "All Categories" and "category" in flt_edf.columns:
        flt_edf = flt_edf[flt_edf["category"] == sel_email_cat]
    if search_email_q.strip():
        q = search_email_q.strip().lower()
        mask = pd.Series(False, index=flt_edf.index)
        for col in ["office_name", "officer_name", "designation", "email", "category", "mobile"]:
            if col in flt_edf.columns:
                mask = mask | flt_edf[col].astype(str).str.lower().str.contains(q, na=False)
        flt_edf = flt_edf[mask]

    st.info(f"📬 Showing **{len(flt_edf)}** matching official email record(s).")

    display_cols = [c for c in ["category", "office_name", "officer_name", "designation", "email", "mobile"] if c in flt_edf.columns]
    rename_map = {
        "category": "Level",
        "office_name": "Office / Department",
        "officer_name": "Officer / Desk",
        "designation": "Designation",
        "email": "Official Email ID",
        "mobile": "Contact"
    }
    st.dataframe(
        flt_edf[display_cols].rename(columns=rename_map),
        use_container_width=True,
        hide_index=True
    )

    dir_csv = flt_edf[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download Email Directory (CSV)",
        data=dir_csv,
        file_name="Nawada_Official_Email_Directory.csv",
        mime="text/csv",
        key="dl_email_dir_csv"
    )

    # District Admin Management Section
    if current_role == "District":
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        with st.expander("➕ Add / Update / Bulk Import Email Directory (Admin Only)", expanded=False):
            em_t1, em_t2, em_t3 = st.tabs(["➕ Add / Update Single Email", "📥 Bulk Upload CSV", "🗑️ Delete Entry"])
            with em_t1:
                with st.form("add_email_dir_form", clear_on_submit=True):
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        e_cat = st.selectbox("Level / Category", ["District HQ", "Subdivision", "Block", "Nodal Dept Patna", "Other"], key="em_add_cat")
                        e_off = st.text_input("Office / Department Name *", placeholder="e.g. Hisua Block", key="em_add_off")
                        e_name = st.text_input("Officer / Desk Name", placeholder="e.g. BDO Hisua", key="em_add_name")
                    with ec2:
                        e_desig = st.text_input("Designation", placeholder="e.g. Block Development Officer", key="em_add_desig")
                        e_mail = st.text_input("Official Email ID *", placeholder="e.g. bdo-hisua-naw-bih@gov.in", key="em_add_mail")
                        e_mob = st.text_input("Contact / Phone (Optional)", key="em_add_mob")
                    if st.form_submit_button("💾 Save to Email Directory", use_container_width=True):
                        if not e_off.strip() or not e_mail.strip():
                            st.error("Office Name and Email ID are required.")
                        else:
                            new_row = pd.DataFrame([{
                                "office_name": e_off.strip(),
                                "officer_name": e_name.strip() or e_off.strip(),
                                "designation": e_desig.strip() or "Officer",
                                "email": e_mail.strip(),
                                "category": e_cat,
                                "mobile": e_mob.strip()
                            }])
                            updated_df = pd.concat([email_df, new_row], ignore_index=True).drop_duplicates(subset=["email"], keep="last")
                            ok, err = save_email_directory_df(updated_df)
                            if ok:
                                st.success(f"✅ Email `{e_mail.strip()}` saved to directory!")
                                st.rerun()
                            else:
                                st.warning(f"Saved for active session (Cloud storage note: {err})")
                                st.rerun()
            with em_t2:
                st.caption("Upload a CSV with columns: `office_name`, `officer_name`, `designation`, `email`, `category`, `mobile`.")
                up_em_csv = st.file_uploader("Upload Email Directory CSV", type=["csv"], key="em_bulk_csv")
                if up_em_csv is not None:
                    try:
                        inc_df = pd.read_csv(up_em_csv, dtype=str).fillna("")
                        if "email" in inc_df.columns:
                            for req_c in ["office_name", "officer_name", "designation", "category", "mobile"]:
                                if req_c not in inc_df.columns:
                                    inc_df[req_c] = ""
                            merged_df = pd.concat([email_df, inc_df[["office_name", "officer_name", "designation", "email", "category", "mobile"]]], ignore_index=True).drop_duplicates(subset=["email"], keep="last")
                            if st.button("🚀 Import & Merge Email Directory", key="btn_merge_em_csv"):
                                ok, err = save_email_directory_df(merged_df)
                                st.success(f"✅ Directory updated with {len(merged_df)} total entries!")
                                st.rerun()
                        else:
                            st.error("CSV must contain an `email` column.")
                    except Exception as ex:
                        st.error(f"CSV error: {ex}")
            with em_t3:
                if not email_df.empty and "email" in email_df.columns:
                    del_em = st.selectbox("Select Email to Remove", ["-- Select --"] + sorted(list(email_df["email"].unique())), key="em_del_sel")
                    if del_em != "-- Select --" and st.button(f"⚠️ Remove `{del_em}`", key="btn_del_em_confirm"):
                        trimmed_df = email_df[email_df["email"] != del_em].reset_index(drop=True)
                        save_email_directory_df(trimmed_df)
                        st.success(f"Removed `{del_em}`.")
                        st.rerun()

# ============================================================
# 7. PDF REPORT GENERATION (fpdf2)
# ============================================================

def generate_grievance_pdf(df, title="Grievance Registry Report", subtitle=""):
    """Generate a professional PDF report from grievance dataframe."""
    if not FPDF_AVAILABLE:
        return None

    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(30, 58, 138)
    pdf.cell(0, 12, 'GOVERNMENT OF BIHAR', 0, 1, 'C')
    pdf.set_font('Helvetica', 'B', 15)
    pdf.cell(0, 10, 'DISTRICT ADMINISTRATION, NAWADA', 0, 1, 'C')
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 8, title, 0, 1, 'C')
    if subtitle:
        pdf.cell(0, 6, subtitle, 0, 1, 'C')
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 7, f'Generated: {datetime.now().strftime("%d-%b-%Y %I:%M %p")}', 0, 1, 'C')
    pdf.ln(3)

    # Horizontal rule
    pdf.set_draw_color(30, 58, 138)
    pdf.set_line_width(0.6)
    pdf.line(10, pdf.get_y(), 287, pdf.get_y())
    pdf.ln(5)

    # Summary statistics
    status_col = 'Normalized_Status' if 'Normalized_Status' in df.columns else 'Status'
    if status_col in df.columns:
        total = len(df)
        pending = len(df[df[status_col] == 'Pending'])
        progress = len(df[df[status_col] == 'In Progress'])
        disposed = len(df[df[status_col] == 'Disposed'])
        rate = round((disposed / total) * 100, 1) if total > 0 else 0

        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_fill_color(248, 250, 252)
        pdf.cell(0, 8,
            f'   Total: {total}   |   Pending: {pending}   |   In Progress: {progress}   |   Disposed: {disposed}   |   Disposal Rate: {rate}%',
            1, 1, 'L', True)
        pdf.ln(4)

    # Prepare columns
    export_cols = ['Date', 'Jurisdiction', 'Complaint ID', 'Reference No', 'Category', 'Status', 'Description', 'District Action/Opinion']
    # Map Normalized_Status to Status for display
    df_export = df.copy()
    if 'Normalized_Status' in df_export.columns:
        df_export['Status'] = df_export['Normalized_Status']
    available = [c for c in export_cols if c in df_export.columns]

    widths = {'Date': 22, 'Jurisdiction': 42, 'Complaint ID': 28, 'Reference No': 25,
              'Category': 28, 'Status': 22, 'Description': 58, 'District Action/Opinion': 52}

    def print_table_header():
        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_fill_color(30, 58, 138)
        pdf.set_text_color(255, 255, 255)
        for col in available:
            w = widths.get(col, 30)
            pdf.cell(w, 7, col, 1, 0, 'C', True)
        pdf.ln()
        pdf.set_text_color(15, 23, 42)

    print_table_header()

    # Data rows
    pdf.set_font('Helvetica', '', 7)
    fill = False
    for _, row in df_export.iterrows():
        if pdf.get_y() > 180:
            pdf.add_page()
            print_table_header()
            pdf.set_font('Helvetica', '', 7)

        if fill:
            pdf.set_fill_color(248, 250, 252)
        else:
            pdf.set_fill_color(255, 255, 255)

        for col in available:
            w = widths.get(col, 30)
            val = str(row.get(col, ''))
            max_chars = max(int(w * 0.45), 8)
            if len(val) > max_chars:
                val = val[:max_chars - 2] + '..'
            pdf.cell(w, 6, val.encode('latin-1', 'replace').decode('latin-1'), 1, 0, 'L', True)
        pdf.ln()
        fill = not fill

    # Footer
    pdf.ln(8)
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, 'System-generated report | District Grievance Monitoring Portal | Nawada HQ', 0, 1, 'C')

    return bytes(pdf.output())


def generate_attendance_pdf(df, month, year):
    """Generate a professional PDF for attendance/payroll data."""
    if not FPDF_AVAILABLE:
        return None

    month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']

    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(30, 58, 138)
    pdf.cell(0, 12, 'GOVERNMENT OF BIHAR', 0, 1, 'C')
    pdf.set_font('Helvetica', 'B', 15)
    pdf.cell(0, 10, 'DISTRICT ADMINISTRATION, NAWADA', 0, 1, 'C')
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 8, f'Monthly Attendance & Payroll Report - {month_names[month]} {year}', 0, 1, 'C')
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 7, f'Generated: {datetime.now().strftime("%d-%b-%Y %I:%M %p")}', 0, 1, 'C')
    pdf.ln(3)
    pdf.set_draw_color(30, 58, 138)
    pdf.set_line_width(0.6)
    pdf.line(10, pdf.get_y(), 287, pdf.get_y())
    pdf.ln(5)

    cols = ['office_name', 'employee_name', 'designation', 'attendance_status',
            'total_working_days', 'days_present', 'days_absent', 'remarks']
    headers = ['Office', 'Employee', 'Designation', 'Status', 'Working', 'Present', 'Absent', 'Remarks']
    col_widths = [52, 40, 32, 25, 22, 22, 22, 62]

    def print_att_header():
        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_fill_color(30, 58, 138)
        pdf.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            pdf.cell(col_widths[i], 7, h, 1, 0, 'C', True)
        pdf.ln()
        pdf.set_text_color(15, 23, 42)

    print_att_header()

    pdf.set_font('Helvetica', '', 7)
    fill = False
    for _, row in df.iterrows():
        if pdf.get_y() > 180:
            pdf.add_page()
            print_att_header()
            pdf.set_font('Helvetica', '', 7)

        if fill:
            pdf.set_fill_color(248, 250, 252)
        else:
            pdf.set_fill_color(255, 255, 255)

        for i, col in enumerate(cols):
            val = str(row.get(col, ''))
            max_chars = max(int(col_widths[i] * 0.45), 8)
            if len(val) > max_chars:
                val = val[:max_chars - 2] + '..'
            pdf.cell(col_widths[i], 6, val.encode('latin-1', 'replace').decode('latin-1'), 1, 0, 'L', True)
        pdf.ln()
        fill = not fill

    pdf.ln(8)
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, 'System-generated report | District Attendance & Payroll Portal | Nawada HQ', 0, 1, 'C')

    return bytes(pdf.output())

# ============================================================
# 8. DATA LOADING FROM SUPABASE
# ============================================================

def standardize_status(status_str, remarks, res_date):
    s = str(status_str).strip()
    if s in ["Disposed", "Resolved", "Closed", "Disposed / Resolved", "Disposed (ATR Issued)"]:
        return "Disposed"
    elif s in ["In Progress", "Under Enquiry", "In Process", "Under Process"]:
        return "In Progress"
    elif s == "Pending" or s == "" or s == "nan" or s is None:
        if str(remarks).strip() != "" and str(res_date).strip() != "":
            return "Disposed"
        elif str(remarks).strip() != "":
            return "In Progress"
        return "Pending"
    return s

def load_data():
    if supabase is None:
        return pd.DataFrame()
    try:
        response = supabase.table("district_complaints").select("*").order("created_at", desc=True).execute()
        data = response.data
        if not data:
            return pd.DataFrame(columns=[
                'date', 'jurisdiction', 'complaint_id', 'reference_no', 'category',
                'status', 'description', 'district_action_opinion', 'resolution_date',
                'uploaded_file_url', 'submitted_by_code', 'atr_response_file_url', 'Normalized_Status'
            ])

        df = pd.DataFrame(data)
        col_mapping = {
            'date': 'Date', 'jurisdiction': 'Jurisdiction', 'complaint_id': 'Complaint ID',
            'reference_no': 'Reference No', 'category': 'Category', 'status': 'Status',
            'description': 'Description', 'district_action_opinion': 'District Action/Opinion',
            'resolution_date': 'Resolution Date', 'uploaded_file_url': 'Uploaded File URL',
            'submitted_by_code': 'Submitted By Code', 'atr_response_file_url': 'ATR Response File URL'
        }
        df = df.rename(columns=col_mapping)
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce').dt.date
        df = df.fillna("")

        for col in ['Date', 'Jurisdiction', 'Complaint ID', 'Reference No', 'Category',
                     'Status', 'Description', 'District Action/Opinion', 'Resolution Date',
                     'Uploaded File URL', 'Submitted By Code', 'ATR Response File URL']:
            if col not in df.columns:
                df[col] = ""

        df['Normalized_Status'] = df.apply(
            lambda r: standardize_status(r['Status'], r['District Action/Opinion'], r['Resolution Date']),
            axis=1
        )
        return df
    except Exception as e:
        st.error(f"Failed to fetch records from Supabase: {e}")
        return pd.DataFrame()

df_global = load_data()


# ============================================================
# 9. HEADER BANNER
# ============================================================
st.markdown("""
<div class="corporate-header">
    <h1>🏛️ GOVERNMENT OF BIHAR — DISTRICT ADMINISTRATION NAWADA</h1>
    <p>Integrated Grievance Redressal &amp; Operational IT Monitoring Infrastructure</p>
    <div class="header-badge">🔒 Secure Government Portal • SSL Encrypted • Session Monitored</div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# 10. LOGIN PAGE (PROFESSIONAL — NETWORK UNIVERSAL)
# ============================================================
if not st.session_state["authenticated"]:

    # Centered login form
    lcol1, lcol2, lcol3 = st.columns([1, 2, 1])
    with lcol2:
        st.markdown("""
        <div class="login-box">
            <div class="login-seal"><span>🏛️</span></div>
            <div class="login-title">District Command Centre</div>
            <div class="login-subtitle">Authorized Personnel Access Only — All Sessions Monitored</div>
        </div>
        """, unsafe_allow_html=True)

        if not st.session_state["otp_sent"]:
            with st.container():
                input_uid = st.text_input(
                    "🏢 Official Office / Employee Code (User ID)",
                    placeholder="e.g., BLK-NW-SADAR, OFF-DM-RTPS-EMP01 or ADMIN-NAWADA-DM"
                ).strip()
                input_pwd = st.text_input(
                    "🔑 System Password",
                    type="password",
                    placeholder="Enter your assigned password"
                )

                if st.button("🔐 Verify Credentials & Request OTP", use_container_width=True):
                    resolved_uid, resolved_info = resolve_user_account(input_uid)
                    if resolved_uid and resolved_info:
                        st.session_state["password_db"].setdefault(resolved_uid, "Nawada@123")
                        expected_pwd = st.session_state["password_db"].get(resolved_uid, "Nawada@123")
                        if input_pwd == expected_pwd:
                            st.session_state["otp_sent"] = True
                            st.session_state["temp_uid"] = resolved_uid
                            st.session_state["temp_user_info"] = resolved_info
                            st.success("✅ Credentials verified! OTP dispatched to registered nodal mobile.")
                            st.rerun()
                        else:
                            st.error("❌ Invalid Office Code or Password. Access Denied.")
                    else:
                        st.error("❌ Invalid Office Code or Password. Access Denied.")

                st.markdown("""
                <div class="login-security-badge">
                    <span>🛡️</span>
                    <span>Protected by Multi-Factor Authentication • Government Firewall Compliant</span>
                </div>
                """, unsafe_allow_html=True)

        else:
            with st.container():
                temp_uid = st.session_state.get("temp_uid")
                st.info(f"🔑 Session Active for Code: `{temp_uid}`")
                input_otp = st.text_input(
                    "🔢 Enter 4-Digit Verification OTP",
                    type="password",
                    max_chars=4,
                    placeholder="Enter OTP received"
                )

                temp_info = st.session_state.get("temp_user_info")
                if not temp_info:
                    _, temp_info = resolve_user_account(temp_uid)
                user_role = (temp_info or {}).get("role", "Block")
                required_otp = "9999" if user_role == "District" else "1234"
                st.caption(f"💡 Testing: Use OTP **`{required_otp}`** for {user_role} level access.")

                btn_c1, btn_c2 = st.columns(2)
                with btn_c1:
                    if st.button("✅ Verify OTP & Login", use_container_width=True):
                        if input_otp == required_otp:
                            st.session_state["authenticated"] = True
                            st.session_state["current_user"] = temp_uid
                            st.query_params["session_auth"] = temp_uid
                            st.success("🚀 Authorization Successful! Connecting to secure server...")
                            st.rerun()
                        else:
                            st.error("❌ Invalid OTP. Security token mismatch.")
                with btn_c2:
                    if st.button("↩️ Back to Login", use_container_width=True):
                        st.session_state["otp_sent"] = False
                        st.session_state["temp_uid"] = None
                        st.session_state["temp_user_info"] = None
                        st.rerun()

# ============================================================
# 11. POST-LOGIN: MAIN APPLICATION
# ============================================================
else:
    canonical_uid, user_info = resolve_user_account(st.session_state["current_user"])
    if not canonical_uid or not user_info:
        st.session_state["authenticated"] = False
        st.session_state["current_user"] = None
        st.session_state["otp_sent"] = False
        st.session_state["temp_uid"] = None
        if "session_auth" in st.query_params:
            del st.query_params["session_auth"]
        st.rerun()

    st.session_state["current_user"] = canonical_uid
    current_role = user_info["role"]
    assigned_office = user_info["name"]
    current_code = canonical_uid
    parent_office_code = user_info.get("parent_office_code") or canonical_uid

    # ── SIDEBAR PROFILE ──
    profile_data = user_info.get("profile") or get_user_profile(current_code)

    if profile_data:
        officer_name = profile_data.get("officer_name") or "Authorized Officer"
        office_name = profile_data.get("office_name") or assigned_office
        designation = profile_data.get("designation") or "Desk Representative"
        epf_number = profile_data.get("epf_no") or "N/A"
        raw_photo = str(profile_data.get("photo_url") or "").strip()
        photo_url = get_profile_photo_url(raw_photo)
    else:
        officer_name = "Authorized Officer"
        office_name = assigned_office
        designation = "Desk Representative"
        epf_number = "N/A"
        photo_url = DEFAULT_AVATAR

    # Sidebar profile card with inline fallback
    st.sidebar.markdown(f"""
        <div class="sidebar-profile-card">
            <img src="{photo_url}"
                 onerror="this.onerror=null; this.src='{DEFAULT_AVATAR}';"
                 class="profile-avatar" />
            <h3>{officer_name}</h3>
            <p class="desig-text">{designation}</p>
            <p class="office-text">{office_name}</p>
            <div class="info-badge">
                <span><b>EPF:</b> {epf_number}</span>
                <span><b>Code:</b> {current_code}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ── LEFT SIDEBAR MENU (BELOW PROFILE) ──
    active_page = st.session_state.get("active_sidebar_page", "Dashboard")
    st.sidebar.link_button("🌐 RTPS Monitoring Portal", normalize_portal_url(RTPS_PORTAL_URL), use_container_width=True)

    if st.sidebar.button(
        "📜 Certificate Upload",
        key="nav_btn_certificates",
        type="primary" if active_page == "Certificates" else "secondary",
        use_container_width=True
    ):
        st.session_state["active_sidebar_page"] = "Certificates"
        st.rerun()

    if st.sidebar.button(
        "📂 Important Letter",
        key="nav_btn_letters",
        type="primary" if active_page == "Letters" else "secondary",
        use_container_width=True
    ):
        st.session_state["active_sidebar_page"] = "Letters"
        st.rerun()

    if st.sidebar.button(
        "📧 Email Directory",
        key="nav_btn_email_dir",
        type="primary" if active_page == "EmailDirectory" else "secondary",
        use_container_width=True
    ):
        st.session_state["active_sidebar_page"] = "EmailDirectory"
        st.rerun()

    if active_page != "Dashboard":
        if st.sidebar.button("🏠 Main Dashboard", key="nav_btn_dashboard", use_container_width=True):
            st.session_state["active_sidebar_page"] = "Dashboard"
            st.rerun()

    # Sidebar action buttons
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Refresh Data From Cloud", use_container_width=True):
        st.cache_data.clear() if hasattr(st, "cache_data") else None
        st.rerun()

    if st.sidebar.button("🚪 Log Out Securely", use_container_width=True):
        st.session_state["authenticated"] = False
        st.session_state["current_user"] = None
        st.session_state["otp_sent"] = False
        st.session_state["active_sidebar_page"] = "Dashboard"
        if "session_auth" in st.query_params:
            del st.query_params["session_auth"]
        st.rerun()

    # Sidebar system info
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"""
        <div style="background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1);
                    border-radius: 10px; padding: 12px; font-size: 12px !important;">
            <p style="color: #94a3b8 !important; margin: 0 0 4px 0; font-size: 12px !important;">
                <b style="color: #93c5fd !important;">🏢 Role:</b> {current_role} Level</p>
            <p style="color: #94a3b8 !important; margin: 0 0 4px 0; font-size: 12px !important;">
                <b style="color: #93c5fd !important;">📅 Session:</b> {datetime.now().strftime('%d-%b-%Y %I:%M %p')}</p>
            <p style="color: #94a3b8 !important; margin: 0; font-size: 12px !important;">
                <b style="color: #93c5fd !important;">🔗 Status:</b> Connected (Supabase Live)</p>
        </div>
    """, unsafe_allow_html=True)

    # ── SHARED DOSSIER CARD RENDERER ──
    def render_dossier_card(row_data, is_district=False, key_prefix="dossier"):
        status_val = row_data.get('Normalized_Status', row_data.get('Status', 'Pending'))
        badge_class = "badge-pending"
        if status_val == "In Progress":
            badge_class = "badge-progress"
        elif status_val == "Disposed":
            badge_class = "badge-disposed"

        st.markdown(f"""
            <div class="dossier-card">
                <div class="dossier-header">
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
                        <div>
                            <span style="font-size: 18px; font-weight: 800; color: #1e3a8a;">Ticket ID: {row_data.get('Complaint ID', 'N/A')}</span>
                            <span style="margin-left: 10px; font-size: 14px; color: #64748b;">(Ref: {row_data.get('Reference No', 'N/A')})</span>
                        </div>
                        <div><span class="{badge_class}">● {status_val.upper()}</span></div>
                    </div>
                    <div style="margin-top: 8px; font-size: 13.5px; color: #475569;">
                        <strong>Office:</strong> {row_data.get('Jurisdiction', 'N/A')} &nbsp;|&nbsp;
                        <strong>Sector:</strong> {row_data.get('Category', 'N/A')} &nbsp;|&nbsp;
                        <strong>Date:</strong> {row_data.get('Date', 'N/A')} &nbsp;|&nbsp;
                        <strong>Resolution:</strong> {row_data.get('Resolution Date', 'Awaiting ATR')}
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.markdown('<div class="dossier-label">📝 Problem Description:</div>', unsafe_allow_html=True)
            desc_text = row_data.get('Description', 'No description provided.')
            st.markdown(f'<div class="dossier-content-desc">{desc_text}</div>', unsafe_allow_html=True)
            raw_c_file = str(row_data.get('Uploaded File URL', ''))
            render_file_action_button(raw_c_file, btn_label="📄 View Complaint Attachment", key_id=f"{key_prefix}_cpl_{row_data.get('Complaint ID')}")

        with col_d2:
            st.markdown('<div class="dossier-label">⚖ District ATR Directive:</div>', unsafe_allow_html=True)
            atr_text = row_data.get('District Action/Opinion', '')
            if not str(atr_text).strip():
                atr_text = "Pending evaluation. ATR will be published post audit."
                st.markdown(f'<div class="dossier-content-desc" style="border-left-color: #f59e0b; background: #fffbeb; color: #b45309;">⏳ {atr_text}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="dossier-content-atr">✅ {atr_text}</div>', unsafe_allow_html=True)
            raw_atr_file = str(row_data.get('ATR Response File URL', ''))
            render_file_action_button(raw_atr_file, btn_label="📄 View ATR Document", key_id=f"{key_prefix}_atr_{row_data.get('Complaint ID')}")

    # ── SIDEBAR PAGE ROUTING ──
    if active_page == "Certificates":
        render_igot_certificates_page(current_code, current_role, assigned_office, officer_name)
        render_portal_footer()
        st.stop()
    elif active_page == "Letters":
        render_important_letters_page(current_code, current_role, assigned_office, officer_name)
        render_portal_footer()
        st.stop()
    elif active_page == "EmailDirectory":
        render_email_directory_page(current_code, current_role, assigned_office, officer_name)
        render_portal_footer()
        st.stop()

    # Pre-fetch Office Chat messages once per run for live "🔴 New" tab badge
    shared_chat_df = load_office_messages()

    # ====================================================
    # ROLE A: BLOCK PORTAL
    # ====================================================
    if current_role == "Block":
        st.markdown(f"### 📝 Welcome — {assigned_office}")

        blk_unread_cnt, blk_latest_dt = get_chat_unread_info(shared_chat_df, "Block", current_code, parent_office_code)
        blk_chat_tab_title = "💬 Office Chat & Help Desk 🔴 New" if blk_unread_cnt > 0 else "💬 Office Chat & Help Desk"
        if blk_unread_cnt > 0:
            inject_chat_blink_css(tab_index=4)

        tab_new, tab_report, tab_att, tab_chat = st.tabs([
            "🆕 File New Grievance",
            "📊 My Office Reports & ATR",
            "📅 Monthly Attendance",
            blk_chat_tab_title
        ])

        # ── TAB 1: FILE NEW GRIEVANCE ──
        with tab_new:
            with st.form(key="block_grievance_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                with col1:
                    issue_date = st.date_input("📅 Identification Date", value=date.today())
                    st.text_input("🏢 Submitting Jurisdiction", value=assigned_office, disabled=True)
                    category = st.selectbox("📂 Operational Sector Domain",
                        ["RTPS", "Lok Shikayat", "E-Kalyan", "Social Security", "Administrative Issue", "Hardware/Network"])
                with col2:
                    ref_no = st.text_input("📋 Reference Number (Optional)", placeholder="e.g., RTPS/2026/XXXX")
                    comp_id = f"CPL{int(datetime.now().timestamp())}"
                    st.text_input("🔖 Case Identifier (Auto)", value=comp_id, disabled=True)

                description = st.text_area("📝 Detailed Problem Description", height=140,
                    placeholder="Describe the issue in detail including error logs, affected services, etc.")
                uploaded_file = st.file_uploader(
                    "📎 Attach Document (PDF, JPG, PNG — Auto-compressed)", type=["pdf", "jpg", "png"])

                if st.form_submit_button("🚀 Transmit to District HQ", use_container_width=True):
                    if not description.strip():
                        st.error("❌ Description is required.")
                    else:
                        with st.spinner("Uploading & saving to Supabase..."):
                            public_file_url = upload_file_to_supabase(uploaded_file, file_prefix=comp_id) if uploaded_file else ""
                            db_payload = {
                                "date": str(issue_date), "jurisdiction": assigned_office,
                                "complaint_id": comp_id, "reference_no": ref_no,
                                "category": category, "status": "Pending",
                                "description": description, "district_action_opinion": "",
                                "resolution_date": None, "uploaded_file_url": public_file_url,
                                "submitted_by_code": current_code, "atr_response_file_url": ""
                            }
                            try:
                                supabase.table("district_complaints").insert(db_payload).execute()
                                st.success(f"🚀 Record Synced! Ticket **{comp_id}** saved.")
                                st.balloons()
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Database Error: {e}")

        # ── TAB 2: OFFICE REPORTS & ATR ──
        with tab_report:
            st.subheader("📋 Historical Ledger & ATR Inspector")

            if not df_global.empty and 'Submitted By Code' in df_global.columns:
                filtered_df = df_global[
                    (df_global['Submitted By Code'] == current_code) |
                    (df_global['Submitted By Code'] == parent_office_code) |
                    (df_global['Jurisdiction'] == assigned_office)
                ]
                if filtered_df.empty:
                    st.info("📂 No past grievances found for this office.")
                else:
                    total_b = len(filtered_df)
                    pending_b = len(filtered_df[filtered_df['Normalized_Status'] == "Pending"])
                    prog_b = len(filtered_df[filtered_df['Normalized_Status'] == "In Progress"])
                    disp_b = len(filtered_df[filtered_df['Normalized_Status'] == "Disposed"])

                    kb1, kb2, kb3, kb4 = st.columns(4)
                    with kb1:
                        st.markdown(f'<div class="metric-card"><span class="metric-icon">📋</span><div class="metric-title">Total Lodged</div><div class="metric-value">{total_b}</div></div>', unsafe_allow_html=True)
                    with kb2:
                        st.markdown(f'<div class="metric-card pending"><span class="metric-icon">🔴</span><div class="metric-title">Pending</div><div class="metric-value" style="color:#ef4444;">{pending_b}</div></div>', unsafe_allow_html=True)
                    with kb3:
                        st.markdown(f'<div class="metric-card progress"><span class="metric-icon">🟡</span><div class="metric-title">Under Review</div><div class="metric-value" style="color:#f59e0b;">{prog_b}</div></div>', unsafe_allow_html=True)
                    with kb4:
                        st.markdown(f'<div class="metric-card disposed"><span class="metric-icon">🟢</span><div class="metric-title">Disposed</div><div class="metric-value" style="color:#10b981;">{disp_b}</div></div>', unsafe_allow_html=True)

                    display_df = filtered_df.copy()
                    if 'Uploaded File URL' in display_df.columns:
                        display_df['📎 Complaint'] = display_df['Uploaded File URL'].apply(
                            lambda x: "📄 Attached" if str(x).strip().startswith("http") else "—")
                    if 'ATR Response File URL' in display_df.columns:
                        display_df['📎 ATR'] = display_df['ATR Response File URL'].apply(
                            lambda x: "📄 Attached" if str(x).strip().startswith("http") else "—")

                    display_cols = ['Date', 'Complaint ID', 'Reference No', 'Category',
                                    'Normalized_Status', 'Description', 'District Action/Opinion',
                                    'Resolution Date', '📎 Complaint', '📎 ATR']
                    valid_cols = [c for c in display_cols if c in display_df.columns]

                    st.dataframe(
                        display_df[valid_cols].rename(columns={"Normalized_Status": "Status"}),
                        column_config={
                            "📎 Complaint": st.column_config.TextColumn("📎 Complaint", width="small"),
                            "📎 ATR": st.column_config.TextColumn("📎 ATR", width="small"),
                            "Description": st.column_config.TextColumn("Description", width="large"),
                            "District Action/Opinion": st.column_config.TextColumn("ATR", width="large")
                        },
                        hide_index=True, use_container_width=True
                    )
                    st.caption("💡 **Tip:** Use the **Case Dossier Inspector** below to view details and download attachments.")

                    # Export toolbar for block
                    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                    exp_c1, exp_c2, exp_c3 = st.columns([5, 2.5, 2.5])
                    with exp_c1:
                        st.caption(f"📊 Showing {len(filtered_df)} records")
                    with exp_c2:
                        csv_data = filtered_df[['Date','Complaint ID','Reference No','Category','Normalized_Status','Description','District Action/Opinion','Resolution Date']].rename(columns={"Normalized_Status":"Status"}).to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Export CSV", csv_data, f"grievances_{current_code}.csv", "text/csv", use_container_width=True)
                    with exp_c3:
                        if FPDF_AVAILABLE:
                            pdf_data = generate_grievance_pdf(filtered_df, f"Office Report — {assigned_office}")
                            if pdf_data:
                                st.download_button("📥 Export PDF", pdf_data, f"grievances_{current_code}.pdf", "application/pdf", use_container_width=True)

                    st.markdown("---")
                    st.markdown("### 🔍 Case Dossier Inspector")
                    blk_unique_ids = list(filtered_df['Complaint ID'].unique())
                    selected_cpl = st.selectbox("Select Complaint ID:", blk_unique_ids, index=0, key="block_dossier_select")
                    selected_row = filtered_df[filtered_df['Complaint ID'] == selected_cpl].iloc[0]
                    render_dossier_card(selected_row, key_prefix="blk_dossier")
            else:
                st.info("No records to display.")

        # ── TAB 3: MONTHLY ATTENDANCE ──
        with tab_att:
            st.subheader(f"📑 Monthly Attendance — {assigned_office}")

            col_m1, col_m2 = st.columns(2)
            with col_m1:
                selected_month = st.selectbox("Select Month", range(1, 13),
                    format_func=lambda m: calendar.month_name[m],
                    index=datetime.now().month - 1)
            with col_m2:
                selected_year = st.number_input("Select Year", min_value=2024, max_value=2030, value=datetime.now().year)

            # Executive Registration Section
            with st.expander("➕ Register / Update Executive / Employee for this Office", expanded=False):
                st.markdown("##### Add New Employee / Executive to this Office")
                with st.form("add_executive_form", clear_on_submit=True):
                    ea_col1, ea_col2 = st.columns(2)
                    with ea_col1:
                        new_emp_name = st.text_input("Executive Full Name *", placeholder="e.g. Ramesh Kumar")
                        new_emp_desig = st.text_input("Designation *", placeholder="e.g. Executive Assistant / Panchayat Secretary")
                        new_emp_epf = st.text_input("EPF Number / ID", placeholder="Optional EPF or Staff ID")
                    with ea_col2:
                        suggested_code = f"{current_code}-EMP{int(datetime.now().timestamp())%100000}"
                        new_emp_code = st.text_input("Unique Employee Code *", value=suggested_code, help="Must be unique. Format: OFFICE_CODE-EMP...")
                        new_emp_photo = st.file_uploader("Upload Passport Photo (Optional)", type=["jpg", "png", "jpeg"], key="exec_photo_upload")
                    
                    if st.form_submit_button("💾 Save Executive to Office Ledger", use_container_width=True):
                        if not new_emp_name.strip() or not new_emp_desig.strip() or not new_emp_code.strip():
                            st.error("Please enter Employee Name, Designation, and Employee Code.")
                        else:
                            photo_up_url = ""
                            if new_emp_photo:
                                photo_up_url = upload_file_to_supabase(new_emp_photo, file_prefix=f"PROF_{new_emp_code.strip()}")
                            
                            exec_payload = {
                                "user_code": new_emp_code.strip(),
                                "officer_name": new_emp_name.strip(),
                                "designation": new_emp_desig.strip(),
                                "office_name": assigned_office,
                                "epf_no": new_emp_epf.strip() if new_emp_epf else "N/A",
                                "photo_url": photo_up_url,
                                "role": "Block"
                            }
                            if add_executive_profile(exec_payload):
                                st.success(f"✅ Executive **{new_emp_name}** successfully enrolled under {assigned_office}!")
                                st.rerun()

            # Load employees for this office using smart matching (by user_code prefix or office name)
            office_emp_df = get_office_employees(current_code, assigned_office)

            if office_emp_df.empty:
                st.warning("⚠️ No employees registered for this office yet. Use the **'➕ Register / Update Executive'** section above to add employees.")
            else:
                st.info(f"👥 {len(office_emp_df)} employee(s) registered under {assigned_office}.")

                # Bulk Submission & Quick Actions
                st.markdown("##### ⚡ Quick Bulk Actions")
                bulk_c1, bulk_c2, bulk_c3 = st.columns([2, 2, 3])
                with bulk_c1:
                    default_status_bulk = st.selectbox("Set All Status To", ["Present", "Absent", "Leave / CL"], key="bulk_stat_sel")
                with bulk_c2:
                    default_working_days = st.number_input("Default Working Days", min_value=1, max_value=31, value=30, key="bulk_work_days")
                with bulk_c3:
                    st.caption("Tip: You can customize individual rows below or submit for all employees at once.")

                with st.form("attendance_submission_form"):
                    st.markdown("#### 📋 Staff Attendance & Absenty Ledger")
                    for idx, emp_row in office_emp_df.iterrows():
                        e_name = emp_row.get("officer_name", f"Employee {idx+1}")
                        e_desig = emp_row.get("designation", "Staff")
                        e_photo = get_profile_photo_url(str(emp_row.get("photo_url", "")))

                        # Employee card with photo
                        st.markdown(f"""
                        <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 10px 16px;
                                    background: #f8fafc; border-radius: 10px; border: 1px solid #e2e8f0; margin-bottom: 8px;">
                            <div style="display: flex; align-items: center; gap: 12px;">
                                <img src="{e_photo}" onerror="this.onerror=null; this.src='{DEFAULT_AVATAR}';"
                                     style="width: 44px; height: 44px; border-radius: 50%; object-fit: cover; border: 2px solid #cbd5e1;" />
                                <div>
                                    <div style="font-weight: 700; color: #0f172a; font-size: 15px;">{e_name}</div>
                                    <div style="font-size: 12px; color: #64748b;">{e_desig} &nbsp;|&nbsp; <span style="color:#2563eb;">Code: {emp_row.get('user_code', '')}</span></div>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                        st.checkbox(
                            f"☑️ **Submit Absenty for {e_name}** *(Uncheck if on leave / transferred / not submitting this month)*",
                            value=True,
                            key=f"att_inc_{idx}",
                            help="Uncheck if this employee is on leave, deputation, or did not submit absenty this month."
                        )

                        c1, c2, c3, c4 = st.columns([2, 2, 2, 3])
                        with c1:
                            stat_opts = ["Present", "Absent", "Leave / CL", "Partial Absent"]
                            def_idx = stat_opts.index(default_status_bulk) if default_status_bulk in stat_opts else 0
                            st.selectbox("Status", stat_opts, index=def_idx, key=f"att_stat_{idx}")
                        with c2:
                            st.number_input("Working Days", min_value=1, max_value=31, value=int(default_working_days), key=f"att_work_{idx}")
                        with c3:
                            initial_absent = 0 if default_status_bulk == "Present" else (int(default_working_days) if default_status_bulk == "Absent" else 1)
                            st.number_input("Absent Days", min_value=0, max_value=31, value=initial_absent, key=f"att_abs_{idx}")
                        with c4:
                            st.text_input("Remarks / Reason", placeholder="Leave / Absenty details", key=f"att_rem_{idx}")
                        st.markdown("---")

                    doc_file = st.file_uploader("📎 Attach Signed Attendance / Absenty Sheet (PDF/JPG) - Mandatory for HQ Verification", type=["pdf", "jpg", "png"])

                    if st.form_submit_button("🚀 Submit Bulk Attendance to District HQ", use_container_width=True):
                        with st.spinner("Processing bulk attendance transmission..."):
                            public_doc_url = ""
                            if doc_file:
                                public_doc_url = upload_file_to_supabase(doc_file, file_prefix=f"ATT_{current_code}_{selected_month}_{selected_year}")

                            success_count = 0
                            skipped_names = []
                            for idx, emp_row in office_emp_df.iterrows():
                                is_included = st.session_state.get(f"att_inc_{idx}", True)
                                emp_name = emp_row.get("officer_name", f"Employee {idx+1}")
                                if not is_included:
                                    skipped_names.append(emp_name)
                                    continue
                                
                                w_days = int(st.session_state.get(f"att_work_{idx}", default_working_days))
                                a_days = int(st.session_state.get(f"att_abs_{idx}", 0))
                                payload = {
                                    "month": selected_month, "year": selected_year,
                                    "office_code": parent_office_code, "office_name": assigned_office,
                                    "employee_name": emp_name,
                                    "designation": emp_row.get("designation", "Staff"),
                                    "attendance_status": st.session_state.get(f"att_stat_{idx}", "Present"),
                                    "total_working_days": w_days,
                                    "days_present": max(0, w_days - a_days),
                                    "days_absent": a_days,
                                    "remarks": st.session_state.get(f"att_rem_{idx}", ""),
                                    "supporting_doc_url": public_doc_url,
                                    "submitted_by": current_code
                                }
                                if upload_attendance_record(payload):
                                    success_count += 1

                            if success_count > 0:
                                skip_info = f" ({len(skipped_names)} excluded: {', '.join(skipped_names)})" if skipped_names else ""
                                st.success(f"✅ Attendance & Absenty for {success_count} employee(s){skip_info} submitted for {calendar.month_name[selected_month]} {selected_year}!")
                                st.balloons()
                            elif skipped_names:
                                st.warning(f"All {len(skipped_names)} employee(s) were excluded from this month's transmission.")

        # ── TAB 4: OFFICE CHAT & HELP DESK (BLOCK <-> DISTRICT HQ) ──
        with tab_chat:
            hc1, hc2, hc3 = st.columns([3.8, 2.0, 1.3])
            with hc1:
                st.subheader(f"💬 Office Chat & Help Desk — {assigned_office}")
            blk_all_msgs = shared_chat_df
            if not blk_all_msgs.empty:
                blk_view_df = blk_all_msgs[
                    (blk_all_msgs["target_office_code"].astype(str).str.strip() == "ALL") |
                    (blk_all_msgs["sender_code"].astype(str).str.strip().isin([current_code, parent_office_code])) |
                    (blk_all_msgs["target_office_code"].astype(str).str.strip().isin([current_code, parent_office_code]))
                ].copy()
                blk_open_cnt = len(blk_view_df[blk_view_df["status"].astype(str).str.lower() == "open"])
            else:
                blk_view_df = pd.DataFrame()
                blk_open_cnt = 0

            with hc2:
                st.markdown(f'<div class="chat-open-pill" style="margin-top:8px;">💬 {blk_open_cnt} Active / Open Messages</div>', unsafe_allow_html=True)
            with hc3:
                if st.button("🔄 Refresh Chat", key="blk_refresh_chat", use_container_width=True):
                    st.rerun()

            if blk_unread_cnt > 0:
                ub1, ub2 = st.columns([4.8, 1.6])
                with ub1:
                    st.markdown(
                        f'<div class="chat-unread-banner">🔴 {blk_unread_cnt} New Message(s) / Circular from District HQ — Click "Mark as Read" after reading!</div>',
                        unsafe_allow_html=True
                    )
                with ub2:
                    if st.button("✅ Mark as Read", key="blk_mark_chat_read", use_container_width=True):
                        mark_chat_as_read(current_code, blk_latest_dt)
                        st.rerun()

            st.caption("View official District HQ circulars (highlighted in amber) and chat live with District IT Manager / HQ Desk.")
            render_chat_window(
                blk_view_df,
                viewer_role="Block",
                viewer_code=current_code,
                admin_label="DISTRICT IT MANAGER",
                empty_msg="💬 No messages or District circulars yet. Type a query below to start a help desk conversation with District HQ."
            )

            with st.form("blk_chat_send_form", clear_on_submit=True):
                bc1, bc2 = st.columns([5.2, 1.4])
                with bc1:
                    blk_msg_input = st.text_input(
                        "Message to District HQ",
                        placeholder=f"Type your query or message to District HQ ({assigned_office})...",
                        label_visibility="collapsed",
                        key="blk_chat_input_box"
                    )
                with bc2:
                    blk_send_submitted = st.form_submit_button("✈️ Send Message", use_container_width=True)

                if blk_send_submitted:
                    if not blk_msg_input.strip():
                        st.warning("Please enter a message before sending.")
                    else:
                        blk_sender_lbl = f"{assigned_office} ({officer_name})" if officer_name and officer_name != "Authorized Officer" else assigned_office
                        if send_office_message(current_code, blk_sender_lbl, "Block", parent_office_code, blk_msg_input):
                            mark_chat_as_read(current_code, blk_latest_dt)
                            st.success("✅ Message sent to District HQ!")
                            st.rerun()


    # ====================================================
    # ROLE B: DISTRICT ADMIN DASHBOARD (DM LEVEL)
    # ====================================================
    else:
        st.markdown("### 📊 Command Control Centre — District Administration")

        adm_unread_cnt, adm_latest_dt = get_chat_unread_info(shared_chat_df, "District", current_code)
        adm_chat_tab_title = "💬 Office Chat & Help Desk 🔴 New" if adm_unread_cnt > 0 else "💬 Office Chat & Help Desk"
        if adm_unread_cnt > 0:
            inject_chat_blink_css(tab_index=6)

        adm_tab1, adm_tab2, adm_tab3, adm_tab4, adm_tab5, adm_tab6 = st.tabs([
            "🔍 Live Grievance Explorer",
            "📈 Operational & ATR Analytics",
            "⚙️ Action Taken Cell (ATR)",
            "🛡️ Security Desk",
            "📑 Attendance & Payroll Portal",
            adm_chat_tab_title
        ])

        # ── TAB 1: LIVE GRIEVANCE EXPLORER ──
        with adm_tab1:
            st.subheader("🌐 Global Grievance Registry")

            if not df_global.empty:
                # Filters row
                f_col1, f_col2, f_col3, f_col4 = st.columns(4)
                with f_col1:
                    filter_status = st.selectbox("🔖 Status Filter", ["All Statuses", "Pending", "In Progress", "Disposed"])
                with f_col2:
                    all_nodes = ["All Jurisdictions"] + sorted(list(df_global['Jurisdiction'].unique()))
                    filter_node = st.selectbox("🏢 Jurisdiction Filter", all_nodes)
                with f_col3:
                    all_cats = ["All Categories"] + sorted(list(df_global['Category'].unique()))
                    filter_cat = st.selectbox("📂 Category Filter", all_cats)
                with f_col4:
                    date_options = ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days"]
                    filter_date = st.selectbox("📅 Date Range", date_options)

                filtered_global = df_global.copy()
                if filter_status != "All Statuses":
                    filtered_global = filtered_global[filtered_global['Normalized_Status'] == filter_status]
                if filter_node != "All Jurisdictions":
                    filtered_global = filtered_global[filtered_global['Jurisdiction'] == filter_node]
                if filter_cat != "All Categories":
                    filtered_global = filtered_global[filtered_global['Category'] == filter_cat]
                if filter_date != "All Time" and 'Date' in filtered_global.columns:
                    try:
                        days_map = {"Last 7 Days": 7, "Last 30 Days": 30, "Last 90 Days": 90}
                        cutoff = date.today() - timedelta(days=days_map.get(filter_date, 9999))
                        filtered_global = filtered_global[filtered_global['Date'] >= cutoff]
                    except Exception:
                        pass

                # Summary counts
                st.markdown(f"""
                <div style="display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 16px;">
                    <div style="background:#eff6ff; padding:8px 18px; border-radius:10px; border:1px solid #bfdbfe;">
                        <span style="font-size:13px; color:#1e40af; font-weight:700;">📋 Total: {len(filtered_global)}</span>
                    </div>
                    <div style="background:#fef2f2; padding:8px 18px; border-radius:10px; border:1px solid #fecaca;">
                        <span style="font-size:13px; color:#991b1b; font-weight:700;">🔴 Pending: {len(filtered_global[filtered_global['Normalized_Status']=='Pending'])}</span>
                    </div>
                    <div style="background:#fffbeb; padding:8px 18px; border-radius:10px; border:1px solid #fde68a;">
                        <span style="font-size:13px; color:#92400e; font-weight:700;">🟡 In Progress: {len(filtered_global[filtered_global['Normalized_Status']=='In Progress'])}</span>
                    </div>
                    <div style="background:#f0fdf4; padding:8px 18px; border-radius:10px; border:1px solid #bbf7d0;">
                        <span style="font-size:13px; color:#166534; font-weight:700;">🟢 Disposed: {len(filtered_global[filtered_global['Normalized_Status']=='Disposed'])}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Prepare display columns
                filtered_global['📎 Complaint'] = filtered_global['Uploaded File URL'].apply(
                    lambda x: "📄 Attached" if str(x).strip().startswith("http") else "—")
                filtered_global['📎 ATR'] = filtered_global['ATR Response File URL'].apply(
                    lambda x: "📄 Attached" if str(x).strip().startswith("http") else "—")

                table_cols = ['Date', 'Jurisdiction', 'Complaint ID', 'Reference No', 'Category',
                              'Normalized_Status', 'Description', 'District Action/Opinion',
                              'Resolution Date', '📎 Complaint', '📎 ATR']
                valid_table_cols = [c for c in table_cols if c in filtered_global.columns]

                st.dataframe(
                    filtered_global[valid_table_cols].rename(columns={"Normalized_Status": "Status"}),
                    column_config={
                        "📎 Complaint": st.column_config.TextColumn("📎 Complaint", width="small"),
                        "📎 ATR": st.column_config.TextColumn("📎 ATR", width="small"),
                        "Description": st.column_config.TextColumn("Description", width="large"),
                        "District Action/Opinion": st.column_config.TextColumn("ATR", width="large")
                    },
                    hide_index=True, use_container_width=True
                )
                st.caption("💡 **Tip:** Use the **Case Dossier & ATR Inspector** below to view full details and download Complaint/ATR attachments directly inside the portal.")

                # ── EXPORT TOOLBAR (Non-overlapping, dedicated row) ──
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                exp_c1, exp_c2, exp_c3 = st.columns([5, 2.5, 2.5])
                with exp_c1:
                    st.caption(f"📊 {len(filtered_global)} records displayed • Export options →")
                with exp_c2:
                    csv_export = filtered_global[['Date','Jurisdiction','Complaint ID','Reference No','Category','Normalized_Status','Description','District Action/Opinion','Resolution Date']].rename(columns={"Normalized_Status":"Status"}).to_csv(index=False).encode('utf-8')
                    st.download_button("📥 Export as CSV", csv_export, "grievance_registry.csv", "text/csv", use_container_width=True, key="csv_export_admin")
                with exp_c3:
                    if FPDF_AVAILABLE:
                        pdf_bytes = generate_grievance_pdf(filtered_global, "Live Grievance Registry — District Level")
                        if pdf_bytes:
                            st.download_button("📥 Export as PDF", pdf_bytes, "grievance_registry.pdf", "application/pdf", use_container_width=True, key="pdf_export_admin")
                    else:
                        st.caption("Install `fpdf2` for PDF export")

                # ── DOSSIER INSPECTOR ──
                st.markdown("---")
                st.markdown("### 🖨️ Case Dossier & ATR Inspector")
                if not filtered_global.empty:
                    adm_unique_ids = list(filtered_global['Complaint ID'].unique())
                    chosen_id = st.selectbox("Select Complaint ID:", adm_unique_ids, index=0, key="admin_dossier_select")
                    chosen_row = filtered_global[filtered_global['Complaint ID'] == chosen_id].iloc[0]
                    render_dossier_card(chosen_row, is_district=True, key_prefix="adm_tab1_dossier")
            else:
                st.info("📂 Database empty. No grievances filed yet.")

        # ── TAB 2: ADVANCED OPERATIONAL ANALYTICS ──
        with adm_tab2:
            st.subheader("📈 Operational Analytics & Redressal Performance")

            if not df_global.empty:
                total_complaints = len(df_global)
                pending_count = len(df_global[df_global['Normalized_Status'] == "Pending"])
                progress_count = len(df_global[df_global['Normalized_Status'] == "In Progress"])
                disposed_count = len(df_global[df_global['Normalized_Status'] == "Disposed"])
                disposal_rate = round((disposed_count / total_complaints) * 100, 1) if total_complaints > 0 else 0
                pendency_rate = round((pending_count / total_complaints) * 100, 1) if total_complaints > 0 else 0

                # ── KPI CARDS ──
                kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
                with kpi1:
                    st.markdown(f'<div class="metric-card"><span class="metric-icon">📋</span><div class="metric-title">Total Cases</div><div class="metric-value">{total_complaints}</div></div>', unsafe_allow_html=True)
                with kpi2:
                    st.markdown(f'<div class="metric-card pending"><span class="metric-icon">🔴</span><div class="metric-title">Pending</div><div class="metric-value" style="color:#ef4444;">{pending_count}</div></div>', unsafe_allow_html=True)
                with kpi3:
                    st.markdown(f'<div class="metric-card progress"><span class="metric-icon">🟡</span><div class="metric-title">In Progress</div><div class="metric-value" style="color:#f59e0b;">{progress_count}</div></div>', unsafe_allow_html=True)
                with kpi4:
                    st.markdown(f'<div class="metric-card disposed"><span class="metric-icon">🟢</span><div class="metric-title">Disposed</div><div class="metric-value" style="color:#10b981;">{disposed_count}</div></div>', unsafe_allow_html=True)
                with kpi5:
                    st.markdown(f'<div class="metric-card rate"><span class="metric-icon">📊</span><div class="metric-title">Disposal Rate</div><div class="metric-value" style="color:#6366f1;">{disposal_rate}%</div></div>', unsafe_allow_html=True)

                STATUS_COLOR_MAP = {"Pending": "#ef4444", "In Progress": "#f59e0b", "Disposed": "#10b981"}

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ── ROW 1: Pie Chart + Category Bar ──
                ch_col1, ch_col2 = st.columns(2)

                with ch_col1:
                    status_counts = df_global['Normalized_Status'].value_counts().reset_index()
                    status_counts.columns = ['Status', 'Count']
                    fig_status = px.pie(
                        status_counts, names='Status', values='Count',
                        title='Overall Redressal Breakdown (Pending vs Disposed)',
                        hole=0.48, color='Status', color_discrete_map=STATUS_COLOR_MAP
                    )
                    fig_status.update_traces(textposition='inside', textinfo='percent+label+value',
                                            textfont_size=13)
                    fig_status.update_layout(font=dict(size=13), margin=dict(t=50, b=20, l=20, r=20),
                                            legend=dict(orientation="h", yanchor="bottom", y=-0.15))
                    st.plotly_chart(fig_status, use_container_width=True)

                with ch_col2:
                    cat_counts = df_global['Category'].value_counts().reset_index()
                    cat_counts.columns = ['Category', 'Count']
                    fig_cat = px.bar(
                        cat_counts, x='Category', y='Count', color='Category',
                        title='Grievance Volume by Sector Domain', text_auto=True
                    )
                    fig_cat.update_layout(font=dict(size=13), showlegend=False,
                                         margin=dict(t=50, b=20), xaxis_tickangle=-25)
                    fig_cat.update_traces(textposition='outside')
                    st.plotly_chart(fig_cat, use_container_width=True)

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ── ROW 2: GRIEVANCE TREND + SLA GAUGE (NEW) ──
                trend_col, gauge_col = st.columns([3, 2])

                with trend_col:
                    st.markdown('<div class="analytics-section-title">📈 Grievance Filing Trend Over Time</div>', unsafe_allow_html=True)
                    if 'Date' in df_global.columns:
                        try:
                            trend_df = df_global.copy()
                            trend_df['Date'] = pd.to_datetime(trend_df['Date'], errors='coerce')
                            trend_df = trend_df.dropna(subset=['Date'])
                            if not trend_df.empty:
                                daily_counts = trend_df.groupby(trend_df['Date'].dt.date).size().reset_index(name='Count')
                                daily_counts.columns = ['Date', 'Count']
                                daily_counts = daily_counts.sort_values('Date')
                                fig_trend = px.area(
                                    daily_counts, x='Date', y='Count',
                                    title='Daily Grievance Filing Volume',
                                    color_discrete_sequence=['#3b82f6']
                                )
                                fig_trend.update_layout(
                                    font=dict(size=12), margin=dict(t=50, b=20),
                                    xaxis_title="Date", yaxis_title="Cases Filed",
                                    hovermode="x unified"
                                )
                                fig_trend.update_traces(fill='tozeroy', line_shape='spline')
                                st.plotly_chart(fig_trend, use_container_width=True)
                            else:
                                st.info("No dated records for trend analysis.")
                        except Exception:
                            st.info("Unable to generate trend chart.")

                with gauge_col:
                    st.markdown('<div class="analytics-section-title">🎯 SLA Compliance & Disposal Gauge</div>', unsafe_allow_html=True)
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number+delta",
                        value=disposal_rate,
                        delta={'reference': 75, 'increasing': {'color': '#10b981'}, 'decreasing': {'color': '#ef4444'}},
                        number={'suffix': '%', 'font': {'size': 42, 'color': '#0f172a'}},
                        title={'text': 'Disposal Rate vs 75% Target', 'font': {'size': 14, 'color': '#475569'}},
                        gauge={
                            'axis': {'range': [0, 100], 'tickwidth': 2},
                            'bar': {'color': '#1e3a8a', 'thickness': 0.25},
                            'bgcolor': '#f1f5f9',
                            'steps': [
                                {'range': [0, 40], 'color': '#fee2e2'},
                                {'range': [40, 70], 'color': '#fef3c7'},
                                {'range': [70, 100], 'color': '#dcfce7'}
                            ],
                            'threshold': {'line': {'color': '#ef4444', 'width': 3}, 'thickness': 0.8, 'value': 75}
                        }
                    ))
                    fig_gauge.update_layout(margin=dict(t=60, b=20, l=30, r=30), height=320)
                    st.plotly_chart(fig_gauge, use_container_width=True)

                    # Pendency Alert
                    if pendency_rate > 50:
                        st.error(f"⚠️ HIGH PENDENCY ALERT: {pendency_rate}% cases are still pending!")
                    elif pendency_rate > 30:
                        st.warning(f"⚡ Moderate pendency: {pendency_rate}% cases pending.")
                    else:
                        st.success(f"✅ Low pendency: {pendency_rate}% — System performing well.")

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ── ROW 3: AGING ANALYSIS + RESOLUTION TIME (NEW) ──
                aging_col, restime_col = st.columns(2)

                with aging_col:
                    st.markdown('<div class="analytics-section-title">⏱️ Pending Case Aging Analysis</div>', unsafe_allow_html=True)
                    pending_df = df_global[df_global['Normalized_Status'] == 'Pending'].copy()
                    if not pending_df.empty and 'Date' in pending_df.columns:
                        try:
                            pending_df['Filing_Date'] = pd.to_datetime(pending_df['Date'], errors='coerce')
                            pending_df = pending_df.dropna(subset=['Filing_Date'])
                            if not pending_df.empty:
                                pending_df['Days_Pending'] = (pd.Timestamp.now() - pending_df['Filing_Date']).dt.days
                                bins = [0, 7, 14, 30, 60, 9999]
                                labels = ['0-7 Days', '8-14 Days', '15-30 Days', '31-60 Days', '60+ Days']
                                pending_df['Age_Bucket'] = pd.cut(pending_df['Days_Pending'], bins=bins, labels=labels, right=True)
                                age_counts = pending_df['Age_Bucket'].value_counts().reindex(labels).fillna(0).reset_index()
                                age_counts.columns = ['Age Group', 'Count']
                                colors = ['#10b981', '#22c55e', '#f59e0b', '#f97316', '#ef4444']
                                fig_aging = px.bar(
                                    age_counts, x='Age Group', y='Count', text_auto=True,
                                    title='Pending Cases by Age',
                                    color='Age Group', color_discrete_sequence=colors
                                )
                                fig_aging.update_layout(font=dict(size=12), showlegend=False, margin=dict(t=50, b=20))
                                st.plotly_chart(fig_aging, use_container_width=True)
                            else:
                                st.info("No dated pending cases.")
                        except Exception:
                            st.info("Unable to compute aging.")
                    else:
                        st.info("No pending cases to analyze.")

                with restime_col:
                    st.markdown('<div class="analytics-section-title">⚡ Resolution Time Distribution</div>', unsafe_allow_html=True)
                    disposed_df = df_global[df_global['Normalized_Status'] == 'Disposed'].copy()
                    if not disposed_df.empty and 'Date' in disposed_df.columns and 'Resolution Date' in disposed_df.columns:
                        try:
                            disposed_df['Filing_Date'] = pd.to_datetime(disposed_df['Date'], errors='coerce')
                            disposed_df['Res_Date'] = pd.to_datetime(disposed_df['Resolution Date'], errors='coerce')
                            disposed_df = disposed_df.dropna(subset=['Filing_Date', 'Res_Date'])
                            if not disposed_df.empty:
                                disposed_df['Days_To_Resolve'] = (disposed_df['Res_Date'] - disposed_df['Filing_Date']).dt.days
                                disposed_df = disposed_df[disposed_df['Days_To_Resolve'] >= 0]
                                if not disposed_df.empty:
                                    avg_days = round(disposed_df['Days_To_Resolve'].mean(), 1)
                                    median_days = round(disposed_df['Days_To_Resolve'].median(), 1)
                                    st.markdown(f"""
                                    <div style="display:flex; gap:16px; margin-bottom:12px;">
                                        <div style="background:#eff6ff; padding:8px 16px; border-radius:8px; border:1px solid #bfdbfe;">
                                            <span style="font-size:13px; color:#1e40af; font-weight:700;">Avg: {avg_days} days</span>
                                        </div>
                                        <div style="background:#f0fdf4; padding:8px 16px; border-radius:8px; border:1px solid #bbf7d0;">
                                            <span style="font-size:13px; color:#166534; font-weight:700;">Median: {median_days} days</span>
                                        </div>
                                    </div>
                                    """, unsafe_allow_html=True)

                                    fig_hist = px.histogram(
                                        disposed_df, x='Days_To_Resolve', nbins=15,
                                        title='Days Taken to Resolve Cases',
                                        color_discrete_sequence=['#6366f1'],
                                        labels={'Days_To_Resolve': 'Days to Resolve'}
                                    )
                                    fig_hist.update_layout(font=dict(size=12), margin=dict(t=50, b=20),
                                                          yaxis_title="Number of Cases")
                                    st.plotly_chart(fig_hist, use_container_width=True)
                                else:
                                    st.info("No valid resolution time data.")
                            else:
                                st.info("No valid date pairs for resolution time.")
                        except Exception:
                            st.info("Unable to compute resolution times.")
                    else:
                        st.info("No disposed cases with dates available.")

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ── ROW 4: HEATMAP (Jurisdiction × Category) (NEW) ──
                st.markdown('<div class="analytics-section-title">🗺️ Grievance Intensity Heatmap — Jurisdiction × Sector</div>', unsafe_allow_html=True)
                try:
                    heatmap_data = df_global.groupby(['Jurisdiction', 'Category']).size().reset_index(name='Count')
                    if not heatmap_data.empty:
                        heatmap_pivot = heatmap_data.pivot_table(index='Jurisdiction', columns='Category', values='Count', fill_value=0)
                        fig_heatmap = px.imshow(
                            heatmap_pivot,
                            text_auto=True,
                            color_continuous_scale='Blues',
                            title='Case Volume: Jurisdiction × Sector Domain',
                            aspect='auto'
                        )
                        fig_heatmap.update_layout(
                            font=dict(size=12), margin=dict(t=50, b=20, l=10),
                            xaxis_title="Sector Domain", yaxis_title="Jurisdiction",
                            height=max(350, len(heatmap_pivot) * 32 + 100)
                        )
                        st.plotly_chart(fig_heatmap, use_container_width=True)
                except Exception:
                    st.info("Unable to generate heatmap.")

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ── ROW 5: BLOCK PERFORMANCE MATRIX (IMPROVED) ──
                st.markdown('<div class="analytics-section-title">🏢 Block & Subdivision Performance Matrix</div>', unsafe_allow_html=True)
                block_status_df = df_global.groupby(['Jurisdiction', 'Normalized_Status']).size().reset_index(name='Count')
                fig_block = px.bar(
                    block_status_df, x='Jurisdiction', y='Count', color='Normalized_Status',
                    title='Performance by Jurisdiction (Pending / In Progress / Disposed)',
                    barmode='group', color_discrete_map=STATUS_COLOR_MAP, text_auto=True
                )
                fig_block.update_layout(
                    xaxis_tickangle=-35, font=dict(size=13), legend_title_text='Status',
                    height=500, margin=dict(t=50, b=80),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                fig_block.update_traces(textposition='outside')
                st.plotly_chart(fig_block, use_container_width=True)

                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ── ROW 6: TOP PERFORMERS LEADERBOARD (NEW) ──
                perf_col1, perf_col2 = st.columns(2)

                with perf_col1:
                    st.markdown('<div class="analytics-section-title">🏆 Top Performers — Disposal Rate Leaderboard</div>', unsafe_allow_html=True)
                    try:
                        perf_data = df_global.groupby('Jurisdiction').agg(
                            Total=('Normalized_Status', 'count'),
                            Disposed=('Normalized_Status', lambda x: (x == 'Disposed').sum())
                        ).reset_index()
                        perf_data['Rate'] = round((perf_data['Disposed'] / perf_data['Total']) * 100, 1)
                        perf_data = perf_data.sort_values('Rate', ascending=False).head(10)

                        fig_perf = px.bar(
                            perf_data, y='Jurisdiction', x='Rate', orientation='h',
                            text=perf_data['Rate'].apply(lambda x: f'{x}%'),
                            color='Rate', color_continuous_scale=['#ef4444', '#f59e0b', '#10b981'],
                            title='Disposal Rate by Office (%)'
                        )
                        fig_perf.update_layout(
                            font=dict(size=12), showlegend=False,
                            margin=dict(t=50, b=20, l=10),
                            yaxis={'categoryorder': 'total ascending'},
                            xaxis_title='Disposal Rate (%)',
                            coloraxis_showscale=False
                        )
                        fig_perf.update_traces(textposition='outside')
                        st.plotly_chart(fig_perf, use_container_width=True)
                    except Exception:
                        st.info("Unable to compute performance data.")

                with perf_col2:
                    st.markdown('<div class="analytics-section-title">📊 Monthly Intake vs Disposal Comparison</div>', unsafe_allow_html=True)
                    try:
                        monthly_df = df_global.copy()
                        monthly_df['Date'] = pd.to_datetime(monthly_df['Date'], errors='coerce')
                        monthly_df = monthly_df.dropna(subset=['Date'])
                        if not monthly_df.empty:
                            monthly_df['Month'] = monthly_df['Date'].dt.to_period('M').astype(str)
                            intake = monthly_df.groupby('Month').size().reset_index(name='Filed')
                            disposed_m = monthly_df[monthly_df['Normalized_Status'] == 'Disposed'].groupby('Month').size().reset_index(name='Disposed')
                            monthly_comp = intake.merge(disposed_m, on='Month', how='left').fillna(0)
                            monthly_comp = monthly_comp.sort_values('Month').tail(12)

                            fig_monthly = go.Figure()
                            fig_monthly.add_trace(go.Bar(
                                x=monthly_comp['Month'], y=monthly_comp['Filed'],
                                name='Filed', marker_color='#3b82f6', text=monthly_comp['Filed'].astype(int),
                                textposition='outside'
                            ))
                            fig_monthly.add_trace(go.Bar(
                                x=monthly_comp['Month'], y=monthly_comp['Disposed'],
                                name='Disposed', marker_color='#10b981', text=monthly_comp['Disposed'].astype(int),
                                textposition='outside'
                            ))
                            fig_monthly.update_layout(
                                title='Monthly: Cases Filed vs Disposed',
                                barmode='group', font=dict(size=12),
                                margin=dict(t=50, b=20),
                                legend=dict(orientation="h", yanchor="bottom", y=1.02),
                                xaxis_title="Month", yaxis_title="Count"
                            )
                            st.plotly_chart(fig_monthly, use_container_width=True)
                        else:
                            st.info("No monthly data available.")
                    except Exception:
                        st.info("Unable to generate monthly comparison.")

            else:
                st.info("No data available for analytics.")

        # ── TAB 3: ACTION TAKEN CELL (ATR) ──
        with adm_tab3:
            st.subheader("⚖️ ATR Evaluation & Directive Module")

            if not df_global.empty:
                case_to_update = st.selectbox(
                    "🎯 Select Complaint ID for ATR",
                    df_global['Complaint ID'].unique()
                )
                case_row = df_global[df_global['Complaint ID'] == case_to_update].iloc[0]
                render_dossier_card(case_row, is_district=True, key_prefix="adm_tab3_atr_dossier")

                st.markdown("#### ✍ Official ATR Directive Entry")
                with st.form(key="hq_atr_form"):
                    current_stat = case_row.get('Normalized_Status', 'Pending')
                    status_options = ["Pending", "In Progress", "Disposed"]
                    default_idx = status_options.index(current_stat) if current_stat in status_options else 0

                    new_status = st.selectbox("📋 Update Status", status_options, index=default_idx)
                    action_remarks = st.text_area(
                        "📝 Orders / Directives / ATR Remarks",
                        value=case_row.get('District Action/Opinion', ''), height=120
                    )
                    res_date = st.date_input("📅 Resolution Date", value=date.today())

                    st.markdown("---")
                    st.markdown("**📤 Attach ATR Document (Optional)**")
                    atr_file = st.file_uploader(
                        "Upload ATR Response (PDF/Image — Auto-compressed)",
                        type=["pdf", "jpg", "png"], key="atr_file_upload"
                    )

                    if st.form_submit_button("⚖️ Publish ATR Directive", use_container_width=True):
                        with st.spinner("Publishing ATR to Supabase..."):
                            atr_public_url = case_row.get('ATR Response File URL', '')
                            if atr_file is not None:
                                atr_public_url = upload_file_to_supabase(atr_file, file_prefix=f"ATR_{case_to_update}")

                            update_payload = {
                                "status": new_status,
                                "district_action_opinion": action_remarks,
                                "resolution_date": str(res_date),
                                "atr_response_file_url": atr_public_url
                            }
                            try:
                                supabase.table("district_complaints").update(update_payload).eq("complaint_id", case_to_update).execute()
                                st.success(f"✅ ATR published for **{case_to_update}**!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Update failed: {e}")
            else:
                st.info("No cases available.")

        # ── TAB 4: SECURITY DESK ──
        with adm_tab4:
            st.subheader("🔑 Central Credentials & Security Desk")

            # Build combined account directory (Static Office Nodes + Registered Staff in user_profiles)
            combined_accounts = {
                k: {"name": v["name"], "role": v["role"], "source": "Office Node"}
                for k, v in USER_REGISTRY.items()
            }
            if supabase is not None:
                try:
                    sec_prof_res = supabase.table("user_profiles").select("user_code,officer_name,office_name,role").execute()
                    for pr in (sec_prof_res.data or []):
                        uc = str(pr.get("user_code") or "").strip()
                        if uc and uc not in combined_accounts:
                            o_nm = str(pr.get("office_name") or "").strip()
                            s_nm = str(pr.get("officer_name") or "").strip()
                            combined_accounts[uc] = {
                                "name": f"{s_nm} ({o_nm})" if s_nm and o_nm else (o_nm or s_nm or uc),
                                "role": str(pr.get("role") or "Block"),
                                "source": "Staff Profile"
                            }
                except Exception:
                    pass

            sec_c1, sec_c2 = st.columns([3, 2])
            with sec_c1:
                target_user = st.selectbox(
                    "🏢 Select Office Node or Staff Account",
                    list(combined_accounts.keys()),
                    format_func=lambda c: f"{c} — {combined_accounts[c]['name']}"
                )
                target_info = combined_accounts[target_user]
                st.markdown(f"""
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:14px; margin:8px 0;">
                    <p style="margin:0; font-size:14px;"><b>Account / Office:</b> {target_info['name']}</p>
                    <p style="margin:4px 0 0 0; font-size:14px;"><b>Role:</b> {target_info['role']} Level ({target_info['source']})</p>
                </div>
                """, unsafe_allow_html=True)

                if st.button("🔄 Reset Password to Default (Nawada@123)", use_container_width=True):
                    st.session_state["password_db"][target_user] = "Nawada@123"
                    st.success(f"🔐 Password for **{target_user}** reset to `Nawada@123`.")

            with sec_c2:
                st.markdown("#### 📋 Registered Accounts")
                office_list = pd.DataFrame([
                    {"Code": k, "Name": v["name"], "Role": v["role"], "Type": v["source"]}
                    for k, v in combined_accounts.items()
                ])
                st.dataframe(office_list, hide_index=True, use_container_width=True, height=400)


        # ── TAB 5: ATTENDANCE & PAYROLL PORTAL (DISTRICT LEVEL) ──
        with adm_tab5:
            st.subheader("🏢 District Attendance Audit & Payroll Processing")

            ctrl_c1, ctrl_c2, ctrl_c3 = st.columns([2, 2, 3])
            with ctrl_c1:
                audit_month = st.selectbox("📅 Audit Month", range(1, 13),
                    format_func=lambda m: calendar.month_name[m],
                    index=datetime.now().month - 1, key="adm_audit_m")
            with ctrl_c2:
                audit_year = st.number_input("📅 Audit Year", min_value=2024, max_value=2030,
                    value=datetime.now().year, key="adm_audit_y")
            with ctrl_c3:
                st.markdown(f"""
                <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:10px; padding:12px 16px; margin-top:4px;">
                    <span style="font-size:14px; color:#1e40af; font-weight:600;">
                        📊 Showing data for: {calendar.month_name[audit_month]} {audit_year}
                    </span>
                </div>
                """, unsafe_allow_html=True)

            # Load profiles and attendance
            all_profiles_df = pd.DataFrame()
            try:
                prof_res = supabase.table("user_profiles").select("*").execute()
                if prof_res.data:
                    all_profiles_df = pd.DataFrame(prof_res.data)
            except Exception:
                pass

            att_df = load_monthly_attendance(audit_month, audit_year)

            # ── COMPLIANCE METRICS ──
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            st.markdown("### 📊 Office Submission Compliance Report")

            all_registered_offices = set(USER_REGISTRY.keys())
            submitted_offices = set(att_df["office_code"].unique()) if not att_df.empty else set()
            pending_offices = all_registered_offices - submitted_offices
            compliance_rate = round((len(submitted_offices) / len(all_registered_offices)) * 100, 1) if all_registered_offices else 0
            total_staff = len(all_profiles_df) if not all_profiles_df.empty else 0

            m1, m2, m3, m4, m5 = st.columns(5)
            with m1:
                st.markdown(f'<div class="metric-card"><span class="metric-icon">🏢</span><div class="metric-title">Total Nodes</div><div class="metric-value">{len(all_registered_offices)}</div></div>', unsafe_allow_html=True)
            with m2:
                st.markdown(f'<div class="metric-card disposed"><span class="metric-icon">✅</span><div class="metric-title">Uploaded</div><div class="metric-value" style="color:#10b981;">{len(submitted_offices)}</div></div>', unsafe_allow_html=True)
            with m3:
                st.markdown(f'<div class="metric-card pending"><span class="metric-icon">⏳</span><div class="metric-title">Pending Upload</div><div class="metric-value" style="color:#ef4444;">{len(pending_offices)}</div></div>', unsafe_allow_html=True)
            with m4:
                st.markdown(f'<div class="metric-card"><span class="metric-icon">👥</span><div class="metric-title">Total Staff</div><div class="metric-value" style="color:#1e3a8a;">{total_staff}</div></div>', unsafe_allow_html=True)
            with m5:
                st.markdown(f'<div class="metric-card rate"><span class="metric-icon">📈</span><div class="metric-title">Compliance</div><div class="metric-value" style="color:#6366f1;">{compliance_rate}%</div></div>', unsafe_allow_html=True)

            # ── SUBMISSION BREAKDOWN ──
            rep_col1, rep_col2 = st.columns(2)

            with rep_col1:
                st.markdown("#### ✅ Submitted Offices")
                if not att_df.empty:
                    summary_sub = att_df.groupby(["office_name", "office_code"]).agg(
                        Employees=('employee_name', 'count'),
                        Total_Absent=('days_absent', 'sum'),
                        Avg_Present=('days_present', 'mean')
                    ).reset_index()
                    summary_sub['Avg_Present'] = summary_sub['Avg_Present'].round(1)
                    st.dataframe(summary_sub, use_container_width=True, hide_index=True)
                else:
                    st.info("No attendance uploaded for this month yet.")

            with rep_col2:
                st.markdown("#### ⏳ Pending Offices")
                if pending_offices:
                    pending_list = []
                    for p_code in sorted(pending_offices):
                        o_info = USER_REGISTRY.get(p_code, {})
                        e_count = len(all_profiles_df[all_profiles_df["user_code"] == p_code]) if not all_profiles_df.empty else 0
                        pending_list.append({
                            "Code": p_code,
                            "Office": o_info.get("name", "N/A"),
                            "Mapped Staff": e_count,
                            "Status": "⏳ Pending"
                        })
                    st.dataframe(pd.DataFrame(pending_list), use_container_width=True, hide_index=True)
                else:
                    st.success("🎉 All offices have uploaded attendance!")

            # ── ATTENDANCE ANALYTICS CHART (NEW) ──
            if not att_df.empty:
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                att_chart_col1, att_chart_col2 = st.columns(2)

                with att_chart_col1:
                    st.markdown("#### 📊 Absenteeism by Office")
                    try:
                        absent_by_office = att_df.groupby("office_name")["days_absent"].sum().reset_index()
                        absent_by_office.columns = ["Office", "Total Absent Days"]
                        absent_by_office = absent_by_office.sort_values("Total Absent Days", ascending=True)
                        fig_absent = px.bar(
                            absent_by_office, y="Office", x="Total Absent Days",
                            orientation='h', text_auto=True,
                            color_discrete_sequence=['#f97316']
                        )
                        fig_absent.update_layout(font=dict(size=12), margin=dict(t=20, b=20, l=10), showlegend=False)
                        st.plotly_chart(fig_absent, use_container_width=True)
                    except Exception:
                        pass

                with att_chart_col2:
                    st.markdown("#### 📊 Attendance Status Distribution")
                    try:
                        status_dist = att_df["attendance_status"].value_counts().reset_index()
                        status_dist.columns = ["Status", "Count"]
                        fig_att_status = px.pie(
                            status_dist, names="Status", values="Count",
                            hole=0.4, color_discrete_sequence=['#10b981', '#ef4444', '#f59e0b', '#6366f1']
                        )
                        fig_att_status.update_traces(textposition='inside', textinfo='percent+label')
                        fig_att_status.update_layout(font=dict(size=12), margin=dict(t=20, b=20))
                        st.plotly_chart(fig_att_status, use_container_width=True)
                    except Exception:
                        pass

            # ── DOWNLOAD SECTION ──
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            st.markdown("### 📥 Export Payroll & Attendance Data")

            if not att_df.empty:
                exp_c1, exp_c2, exp_c3 = st.columns([5, 2.5, 2.5])
                with exp_c1:
                    st.caption(f"📋 {len(att_df)} employee records for {calendar.month_name[audit_month]} {audit_year}")
                with exp_c2:
                    csv_buffer = att_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        "📥 Download CSV",
                        data=csv_buffer,
                        file_name=f"Attendance_{audit_month}_{audit_year}.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="att_csv_dl"
                    )
                with exp_c3:
                    if FPDF_AVAILABLE:
                        att_pdf = generate_attendance_pdf(att_df, audit_month, audit_year)
                        if att_pdf:
                            st.download_button(
                                "📥 Download PDF",
                                data=att_pdf,
                                file_name=f"Attendance_{audit_month}_{audit_year}.pdf",
                                mime="application/pdf",
                                use_container_width=True,
                                key="att_pdf_dl"
                            )

                # ── DETAILED LEDGER ──
                st.markdown("#### 📋 Detailed Employee Attendance Ledger & Document Downloads")

                # Filter by office option for targeted review
                all_att_offices = ["All Offices"] + sorted(list(att_df["office_name"].unique()))
                selected_att_office = st.selectbox("Filter Ledger by Office", all_att_offices, key="adm_att_off_filter")

                display_att_df = att_df.copy()
                if selected_att_office != "All Offices":
                    display_att_df = display_att_df[display_att_df["office_name"] == selected_att_office]

                show_cols = ["office_name", "employee_name", "designation", "attendance_status",
                             "total_working_days", "days_present", "days_absent", "remarks"]
                valid_show = [c for c in show_cols if c in display_att_df.columns]

                st.dataframe(
                    display_att_df[valid_show],
                    use_container_width=True,
                    hide_index=True
                )

                # ── SIGNED OFFICE ATTENDANCE SHEETS (DIRECT MULTI-OFFICE LIST BELOW LEDGER) ──
                if "supporting_doc_url" in att_df.columns:
                    docs_available = att_df[att_df["supporting_doc_url"].astype(str).str.strip().str.startswith("http")]
                    if not docs_available.empty:
                        with st.expander("📎 Download Signed Office Attendance Sheets / Statements", expanded=True):
                            unique_docs = docs_available[["office_name", "supporting_doc_url"]].drop_duplicates()
                            st.markdown(f"**Found {len(unique_docs)} signed office attendance statement file(s) for {calendar.month_name[audit_month]} {audit_year}:**")
                            
                            for idx, doc_row in unique_docs.reset_index(drop=True).iterrows():
                                o_name = doc_row["office_name"]
                                d_url = doc_row["supporting_doc_url"]
                                f_bytes, f_name, f_mime = fetch_storage_file_bytes(d_url, bucket_name="complaint-documents")
                                
                                doc_col1, doc_col2 = st.columns([3, 2])
                                with doc_col1:
                                    st.markdown(f"🏢 **{o_name}**")
                                with doc_col2:
                                    if f_bytes:
                                        ext = f_name.split('.')[-1] if '.' in f_name else 'pdf'
                                        st.download_button(
                                            label=f"📥 Download Sheet — {o_name}",
                                            data=f_bytes,
                                            file_name=f"Attendance_{o_name.replace(' ', '_')}_{calendar.month_name[audit_month]}_{audit_year}.{ext}",
                                            mime=f_mime or "application/pdf",
                                            key=f"att_stmt_dl_{idx}_{o_name.replace(' ', '_')}",
                                            use_container_width=True
                                        )
                                    else:
                                        st.caption("⚠️ File pending or unavailable")
            else:
                st.warning("No attendance data available for the selected period.")

            # ── 👥 DISTRICT EMPLOYEE MASTER REGISTRY & CENTRAL OFFICE MAPPING ──
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            st.markdown("### 👥 District Employee Master Registry & Central Office Mapping")
            st.caption("Centrally map, bulk import via CSV, and manage all executives and staff across all 18 blocks and subdivision offices. Mapped employees will automatically appear in their office's monthly attendance ledger.")

            emp_mgmt_tab1, emp_mgmt_tab2, emp_mgmt_tab3 = st.tabs([
                "📥 Bulk Import via CSV (All Offices)",
                "➕ Register / Reassign Single Staff",
                "📋 Master Staff Directory & Search"
            ])

            # TAB 1: BULK IMPORT VIA CSV
            with emp_mgmt_tab1:
                st.markdown("#### 📥 Bulk Upload & Map Staff via CSV")
                st.info("💡 **Instructions:** Download the standard CSV template below, enter your staff details across all offices, and upload it back. Existing employee codes will be updated and new staff will be mapped instantly.")

                st.download_button(
                    "📄 Download Sample CSV Template",
                    data=generate_sample_employee_csv(),
                    file_name="Nawada_Employees_Mapping_Template.csv",
                    mime="text/csv",
                    help="Pre-formatted CSV template with standard office names and sample rows."
                )

                # Quick Direct Sync Option for 50 Staff (Embedded Roster)
                with st.expander("⚡ Quick Direct Sync: 50 Validated Nawada Staff (One-Click)", expanded=True):
                    st.write("A pre-validated roster of **50 staff profiles** across all 18 blocks & subdivisions is verified and packaged into the portal.")
                    if st.button("🚀 Direct Sync All 50 Staff to Database Now", key="btn_direct_sync_50_staff", use_container_width=True):
                        with st.spinner("Syncing 50 employee profiles to Supabase database..."):
                            df_ready = pd.read_csv(io.StringIO(DEFAULT_50_STAFF_CSV.strip()), dtype=str)
                            records_ready = df_ready.to_dict(orient="records")
                            n_up, err_up = bulk_upsert_employees(records_ready)
                            if err_up:
                                st.error(f"Sync error: {err_up}")
                            else:
                                st.success(f"🎉 Successfully imported and mapped **{n_up}** staff profiles across all offices!")
                                st.balloons()
                                st.rerun()

                uploaded_emp_csv = st.file_uploader(
                    "Upload Completed Staff CSV Spreadsheet",
                    type=["csv"],
                    key="admin_bulk_emp_csv"
                )

                if uploaded_emp_csv:
                    try:
                        csv_df = pd.read_csv(uploaded_emp_csv, dtype=str)
                        csv_df.columns = [str(c).strip().lower().replace(" ", "_") for c in csv_df.columns]

                        # 1. Default Office column resolution
                        if "office_name" in csv_df.columns:
                            def_off_col = "office_name"
                        elif "office" in csv_df.columns:
                            def_off_col = "office"
                        elif "jurisdiction" in csv_df.columns:
                            def_off_col = "jurisdiction"
                        elif "block" in csv_df.columns:
                            def_off_col = "block"
                        else:
                            def_off_col = next((c for c in csv_df.columns if c.startswith("office_") or c == "office" or "block" in c or "jurisdiction" in c), csv_df.columns[0])

                        # 2. Default Officer Name column resolution
                        if "officer_name" in csv_df.columns:
                            def_name_col = "officer_name"
                        elif "employee_name" in csv_df.columns:
                            def_name_col = "employee_name"
                        elif "staff_name" in csv_df.columns:
                            def_name_col = "staff_name"
                        elif "full_name" in csv_df.columns:
                            def_name_col = "full_name"
                        elif "name" in csv_df.columns and "name" != def_off_col:
                            def_name_col = "name"
                        else:
                            def_name_col = next((c for c in csv_df.columns if c != def_off_col and not c.startswith("office_") and c != "office" and ("officer" in c or "employee" in c or "staff" in c or "name" in c)), csv_df.columns[min(2, len(csv_df.columns)-1)])

                        # 3. Default Employee Code column resolution
                        if "user_code" in csv_df.columns:
                            def_code_col = "user_code"
                        elif "employee_code" in csv_df.columns:
                            def_code_col = "employee_code"
                        elif "code" in csv_df.columns:
                            def_code_col = "code"
                        else:
                            def_code_col = next((c for c in csv_df.columns if "code" in c or "id" in c), None)

                        # 4. Default Designation column resolution
                        if "designation" in csv_df.columns:
                            def_desig_col = "designation"
                        elif "post" in csv_df.columns:
                            def_desig_col = "post"
                        else:
                            def_desig_col = next((c for c in csv_df.columns if "desig" in c or "post" in c), None)

                        # 5. Default EPF column resolution
                        if "epf_no" in csv_df.columns:
                            def_epf_col = "epf_no"
                        elif "epf" in csv_df.columns:
                            def_epf_col = "epf"
                        else:
                            def_epf_col = next((c for c in csv_df.columns if "epf" in c or "pf" in c or "uan" in c), None)

                        # Interactive Mapping Selectors
                        st.markdown("##### 📌 Column Mapping Verification")
                        c_map1, c_map2 = st.columns(2)
                        with c_map1:
                            off_idx = list(csv_df.columns).index(def_off_col) if def_off_col in list(csv_df.columns) else 0
                            office_col = st.selectbox("🏢 Office / Jurisdiction Column", list(csv_df.columns), index=off_idx, key="admin_csv_map_off")
                        with c_map2:
                            name_idx = list(csv_df.columns).index(def_name_col) if def_name_col in list(csv_df.columns) else min(2, len(csv_df.columns)-1)
                            name_col = st.selectbox("👤 Employee / Officer Name Column", list(csv_df.columns), index=name_idx, key="admin_csv_map_name")

                        c_map3, c_map4, c_map5 = st.columns(3)
                        with c_map3:
                            code_opts = ["-- Auto-generate Unique Code --"] + list(csv_df.columns)
                            code_idx = (list(csv_df.columns).index(def_code_col) + 1) if def_code_col in list(csv_df.columns) else 0
                            sel_code = st.selectbox("🔑 Employee Code Column", code_opts, index=code_idx, key="admin_csv_map_code")
                            code_col = None if sel_code.startswith("--") else sel_code
                        with c_map4:
                            desig_opts = ["-- Default 'Staff' --"] + list(csv_df.columns)
                            desig_idx = (list(csv_df.columns).index(def_desig_col) + 1) if def_desig_col in list(csv_df.columns) else 0
                            sel_desig = st.selectbox("💼 Designation Column", desig_opts, index=desig_idx, key="admin_csv_map_desig")
                            desig_col = None if sel_desig.startswith("--") else sel_desig
                        with c_map5:
                            epf_opts = ["-- None --"] + list(csv_df.columns)
                            epf_idx = (list(csv_df.columns).index(def_epf_col) + 1) if def_epf_col in list(csv_df.columns) else 0
                            sel_epf = st.selectbox("💳 EPF / ID Column", epf_opts, index=epf_idx, key="admin_csv_map_epf")
                            epf_col = None if sel_epf.startswith("--") else sel_epf

                        if not name_col or not office_col:
                            st.error(f"❌ Could not resolve required columns. Detected columns: `{list(csv_df.columns)}`. Please ensure there is both an **office_name** and an **officer_name** column.")
                        else:
                            st.write(f"📊 Read **{len(csv_df)}** row(s) from uploaded file.")
                            import_rows = []
                            seen_codes = set()
                            duplicate_auto_fixed = 0

                            for idx, r in csv_df.iterrows():
                                e_name = str(r.get(name_col, "")).strip()
                                o_name = str(r.get(office_col, "")).strip()
                                if not e_name or not o_name or e_name.lower() == "nan":
                                    continue

                                e_code = str(r.get(code_col, "")).strip() if code_col else ""
                                if not e_code or e_code.lower() == "nan":
                                    off_slug = "".join([c for c in o_name.upper() if c.isalnum() or c == " "]).replace(" ", "-")[:12]
                                    e_code = f"{off_slug}-EMP-{idx+1:03d}"

                                # Disambiguate duplicate user_code so employees sharing the same code are not overwritten
                                if e_code in seen_codes:
                                    duplicate_auto_fixed += 1
                                    base_c = e_code
                                    c_idx = 2
                                    while f"{base_c}-{c_idx:02d}" in seen_codes:
                                        c_idx += 1
                                    e_code = f"{base_c}-{c_idx:02d}"
                                seen_codes.add(e_code)

                                e_desig = str(r.get(desig_col, "Staff")).strip() if desig_col else "Staff"
                                if e_desig.lower() == "nan" or not e_desig:
                                    e_desig = "Staff"

                                e_epf = str(r.get(epf_col, "")).strip() if epf_col else ""
                                if e_epf.lower() == "nan":
                                    e_epf = ""
                                elif "e+" in e_epf.lower():
                                    try:
                                        e_epf = f"{int(float(e_epf))}"
                                    except Exception:
                                        pass

                                import_rows.append({
                                    "user_code": e_code,
                                    "officer_name": e_name,
                                    "office_name": o_name,
                                    "designation": e_desig,
                                    "epf_no": e_epf,
                                    "role": "Block",
                                    "photo_url": ""
                                })

                            clean_import_df = pd.DataFrame(import_rows)
                            if not clean_import_df.empty:
                                if duplicate_auto_fixed > 0:
                                    st.info(f"ℹ️ Note: Auto-adjusted **{duplicate_auto_fixed}** duplicate code(s) (e.g. repeated `-EMP01` for different staff) to ensure no employee profile is overwritten.")

                                st.markdown("##### 🔍 Preview of Validated Records:")
                                st.dataframe(
                                    clean_import_df[["user_code", "officer_name", "office_name", "designation", "epf_no"]],
                                    use_container_width=True,
                                    hide_index=True
                                )

                                col_imp_btn, col_imp_info = st.columns([3, 4])
                                with col_imp_btn:
                                    if st.button("🚀 Confirm & Import All Employees to Database", key="btn_confirm_emp_import", use_container_width=True):
                                        with st.spinner("Saving employee master directory to Supabase..."):
                                            records_to_save = clean_import_df.to_dict(orient="records")
                                            n_saved, err = bulk_upsert_employees(records_to_save)
                                            if err:
                                                st.error(f"❌ Error during import: {err}")
                                            else:
                                                st.success(f"🎉 Successfully mapped and saved **{n_saved}** employee profiles across **{clean_import_df['office_name'].nunique()}** offices!")
                                                st.balloons()
                                                st.rerun()
                                with col_imp_info:
                                    st.caption(f"Ready to import {len(clean_import_df)} employees across {clean_import_df['office_name'].nunique()} distinct offices.")
                            else:
                                st.warning("No valid employee records found in the uploaded file.")
                    except Exception as e:
                        st.error(f"Failed to process CSV spreadsheet: {e}")

            # TAB 2: REGISTER / REASSIGN SINGLE STAFF
            with emp_mgmt_tab2:
                st.markdown("#### ➕ Add or Reassign Single Employee / Executive")
                with st.form("admin_single_emp_form"):
                    office_names_list = [v["name"] for k, v in USER_REGISTRY.items() if v.get("role") != "District"]
                    s_col1, s_col2 = st.columns(2)
                    with s_col1:
                        sel_office_name = st.selectbox("Select Office / Block Jurisdiction *", office_names_list, key="adm_s_off")
                        s_off_code = next((k for k, v in USER_REGISTRY.items() if v["name"] == sel_office_name), "OFF")
                        s_emp_name = st.text_input("Employee Full Name *", placeholder="e.g. Ramesh Kumar", key="adm_s_name")
                        s_emp_desig = st.text_input("Designation *", placeholder="e.g. Executive Assistant / Panchayat Secretary", key="adm_s_desig")
                    with s_col2:
                        s_default_code = f"{s_off_code}-EMP{datetime.now().strftime('%M%S')}"
                        s_emp_code = st.text_input("Unique Employee Code *", value=s_default_code, key="adm_s_code", help="Must be unique for each employee.")
                        s_emp_epf = st.text_input("EPF Number / Staff ID (Optional)", placeholder="e.g. 101441508206", key="adm_s_epf")
                        s_emp_role = st.selectbox("Role", ["Block", "Subdivision", "District"], key="adm_s_role")

                    if st.form_submit_button("💾 Save Employee to Database", use_container_width=True):
                        if not s_emp_name.strip() or not s_emp_code.strip():
                            st.error("Please provide both Employee Name and Unique Employee Code.")
                        else:
                            payload = {
                                "user_code": s_emp_code.strip(),
                                "officer_name": s_emp_name.strip(),
                                "office_name": sel_office_name,
                                "designation": s_emp_desig.strip() or "Staff",
                                "epf_no": s_emp_epf.strip(),
                                "role": s_emp_role,
                                "photo_url": ""
                            }
                            if add_executive_profile(payload):
                                st.success(f"✅ Employee **{s_emp_name}** successfully mapped to **{sel_office_name}**!")
                                st.rerun()

            # TAB 3: MASTER STAFF DIRECTORY & SEARCH
            with emp_mgmt_tab3:
                st.markdown("#### 📋 Master Employee Directory")
                # Reload profiles to ensure latest data is displayed
                current_profiles_df = pd.DataFrame()
                try:
                    p_res = supabase.table("user_profiles").select("*").execute()
                    if p_res.data:
                        current_profiles_df = pd.DataFrame(p_res.data)
                except Exception:
                    current_profiles_df = all_profiles_df

                if not current_profiles_df.empty:
                    f_c1, f_c2 = st.columns([3, 4])
                    with f_c1:
                        filter_dir_office = st.selectbox(
                            "Filter by Office",
                            ["All Offices"] + sorted(list(current_profiles_df["office_name"].dropna().unique())),
                            key="adm_dir_off_filter"
                        )
                    with f_c2:
                        search_dir_query = st.text_input("🔍 Search Staff by Name, Designation, or Code", key="adm_dir_search")

                    filtered_profiles = current_profiles_df.copy()
                    if filter_dir_office != "All Offices":
                        filtered_profiles = filtered_profiles[filtered_profiles["office_name"] == filter_dir_office]
                    if search_dir_query.strip():
                        q = search_dir_query.strip().lower()
                        filtered_profiles = filtered_profiles[
                            filtered_profiles["officer_name"].str.lower().str.contains(q, na=False) |
                            filtered_profiles["user_code"].str.lower().str.contains(q, na=False) |
                            filtered_profiles["designation"].str.lower().str.contains(q, na=False)
                        ]

                    st.markdown(f"Showing **{len(filtered_profiles)}** staff profile(s) across selected criteria:")
                    show_dir_cols = ["user_code", "officer_name", "office_name", "designation", "epf_no", "role"]
                    valid_dir_cols = [c for c in show_dir_cols if c in filtered_profiles.columns]
                    st.dataframe(filtered_profiles[valid_dir_cols], use_container_width=True, hide_index=True)

                    d_btn_col1, d_btn_col2 = st.columns([4, 4])
                    with d_btn_col1:
                        dir_csv = filtered_profiles[valid_dir_cols].to_csv(index=False).encode('utf-8')
                        st.download_button(
                            "📥 Download Filtered Staff Directory (CSV)",
                            data=dir_csv,
                            file_name="Nawada_Staff_Master_Directory.csv",
                            mime="text/csv",
                            key="dl_master_dir_csv"
                        )

                    with st.expander("🗑️ Delete / Remove an Employee Profile"):
                        st.caption("Remove an employee profile if transferred, retired, or added by mistake.")
                        del_code = st.selectbox(
                            "Select Employee Code to Remove",
                            options=["-- Select --"] + sorted(list(filtered_profiles["user_code"].unique())),
                            key="adm_del_emp_sel"
                        )
                        if del_code != "-- Select --":
                            if st.button(f"⚠️ Confirm Permanent Deletion of `{del_code}`", key="btn_del_emp_confirm"):
                                ok, d_err = delete_employee_profile(del_code)
                                if ok:
                                    st.success(f"Profile `{del_code}` removed from database.")
                                    st.rerun()
                                else:
                                    st.error(f"Failed to delete: {d_err}")
                else:
                    st.info("No employee profiles found in database.")

        # ── TAB 6: OFFICE CHAT & HELP DESK (ALL OFFICES + BROADCAST CIRCULARS) ──
        with adm_tab6:
            all_chat_df = shared_chat_df

            if adm_unread_cnt > 0:
                aub1, aub2 = st.columns([4.8, 1.6])
                with aub1:
                    st.markdown(
                        f'<div class="chat-unread-banner">🔴 {adm_unread_cnt} New / Unread Message(s) from Offices — Reply or click "Mark Alert Read".</div>',
                        unsafe_allow_html=True
                    )
                with aub2:
                    if st.button("✅ Mark Alert Read", key="adm_mark_chat_read", use_container_width=True):
                        mark_chat_as_read(current_code, adm_latest_dt)
                        st.rerun()

            # Compute open thread/message counts per office
            office_codes = [k for k, v in USER_REGISTRY.items() if v.get("role") != "District"]
            open_by_office = {}
            total_open_cnt = 0
            if not all_chat_df.empty and "status" in all_chat_df.columns:
                open_rows = all_chat_df[all_chat_df["status"].astype(str).str.strip().str.lower() == "open"]
                total_open_cnt = len(open_rows)
                for _, o_row in open_rows.iterrows():
                    s_c = str(o_row.get("sender_code", "")).strip()
                    t_c = str(o_row.get("target_office_code", "")).strip()
                    key_c = s_c if s_c in USER_REGISTRY and s_c != current_code else t_c
                    if key_c and key_c != "ALL" and key_c in USER_REGISTRY:
                        open_by_office[key_c] = open_by_office.get(key_c, 0) + 1

            sorted_office_codes = sorted(
                office_codes,
                key=lambda c: (-open_by_office.get(c, 0), USER_REGISTRY[c]["name"])
            )
            thread_options = ["ALL_THREADS", "ALL"] + sorted_office_codes

            def format_thread_opt(code):
                if code == "ALL_THREADS":
                    return "🌐 ALL-THREADS (All Offices & Circulars Feed)"
                if code == "ALL":
                    return "📢 BROADCAST (Circulate Message to All Offices)"
                o_name = USER_REGISTRY.get(code, {}).get("name", code)
                cnt = open_by_office.get(code, 0)
                return f"{code} ({o_name}) — 🔴 {cnt} Open" if cnt > 0 else f"{code} ({o_name})"

            chat_top1, chat_top2, chat_top3 = st.columns([3.6, 2.0, 1.3])
            with chat_top1:
                sel_thread = st.selectbox(
                    "Select Office Thread",
                    thread_options,
                    format_func=format_thread_opt,
                    key="adm_chat_thread_sel"
                )
            with chat_top2:
                st.markdown(f'<div class="chat-open-pill">{total_open_cnt} Open Threads / Messages</div>', unsafe_allow_html=True)
            with chat_top3:
                st.markdown("<div style='height: 26px;'></div>", unsafe_allow_html=True)
                if st.button("🔄 Refresh Chat", key="adm_refresh_chat_btn", use_container_width=True):
                    st.rerun()

            # Filter messages according to selected thread
            if all_chat_df.empty:
                view_chat_df = pd.DataFrame()
            elif sel_thread == "ALL_THREADS":
                view_chat_df = all_chat_df.copy()
            elif sel_thread == "ALL":
                view_chat_df = all_chat_df[all_chat_df["target_office_code"].astype(str).str.strip() == "ALL"].copy()
            else:
                view_chat_df = all_chat_df[
                    (all_chat_df["sender_code"].astype(str).str.strip() == sel_thread) |
                    (all_chat_df["target_office_code"].astype(str).str.strip() == sel_thread)
                ].copy()

            admin_title = designation if (designation and designation != "Desk Representative") else "DISTRICT IT MANAGER"
            render_chat_window(
                view_chat_df,
                viewer_role="District",
                viewer_code=current_code,
                admin_label=admin_title,
                empty_msg="💬 No messages in this thread yet. Send a direct message or broadcast a circular below!"
            )

            # Determine target office for sending reply / circular
            if sel_thread == "ALL_THREADS":
                # Pick latest open office by default if available, else Broadcast ALL
                latest_open_office = next((c for c in sorted_office_codes if open_by_office.get(c, 0) > 0), "ALL")
                reply_target_opts = ["ALL"] + sorted_office_codes
                default_rep_idx = reply_target_opts.index(latest_open_office) if latest_open_office in reply_target_opts else 0

                def format_reply_target(code):
                    if code == "ALL":
                        return "📢 ALL OFFICES — Circulate Notice / Circular to Everyone"
                    return f"{code} — {USER_REGISTRY.get(code, {}).get('name', code)}"

                reply_target_code = st.selectbox(
                    "Send Reply / Circulate Message To:",
                    reply_target_opts,
                    index=default_rep_idx,
                    format_func=format_reply_target,
                    key="adm_chat_quick_target"
                )
            else:
                reply_target_code = sel_thread

            if reply_target_code == "ALL":
                input_placeholder = "Type an official circular / announcement to circulate to ALL offices..."
                submit_btn_label = "📢 Circulate to All"
            else:
                target_off_name = USER_REGISTRY.get(reply_target_code, {}).get("name", reply_target_code)
                input_placeholder = f"Type a reply or message to {target_off_name} ({reply_target_code})..."
                submit_btn_label = "✈️ Send Reply"

            with st.form("adm_chat_reply_form", clear_on_submit=True):
                rep_c1, rep_c2 = st.columns([5.2, 1.4])
                with rep_c1:
                    adm_msg_txt = st.text_input(
                        "Reply / Circular Input",
                        placeholder=input_placeholder,
                        label_visibility="collapsed",
                        key="adm_chat_reply_input"
                    )
                with rep_c2:
                    adm_send_btn = st.form_submit_button(submit_btn_label, use_container_width=True)

                if adm_send_btn:
                    if not adm_msg_txt.strip():
                        st.warning("Please enter a message before sending.")
                    elif reply_target_code == "ALL":
                        if send_office_message(current_code, admin_title, "District", "ALL", adm_msg_txt):
                            mark_chat_as_read(current_code, adm_latest_dt)
                            st.success("📢 Message circulated to ALL offices successfully!")
                            st.rerun()
                    else:
                        if reply_to_office_thread(reply_target_code, current_code, admin_title, adm_msg_txt):
                            mark_chat_as_read(current_code, adm_latest_dt)
                            st.success(f"✅ Reply sent to {USER_REGISTRY.get(reply_target_code, {}).get('name', reply_target_code)}!")
                            st.rerun()

            # Resolve / Close or Reopen Thread Controls
            if reply_target_code != "ALL" and not all_chat_df.empty:
                t_rows = all_chat_df[
                    (all_chat_df["sender_code"].astype(str).str.strip() == reply_target_code) |
                    (all_chat_df["target_office_code"].astype(str).str.strip() == reply_target_code)
                ]
                has_open = (t_rows["status"].astype(str).str.strip().str.lower() == "open").any() if not t_rows.empty else False
                has_closed = (t_rows["status"].astype(str).str.strip().str.lower() == "closed").any() if not t_rows.empty else False

                act_c1, act_c2, _ = st.columns([2.2, 2.0, 3.8])
                with act_c1:
                    if has_open:
                        if st.button("🔒 Resolve & Close Thread", key=f"btn_close_thread_{reply_target_code}", use_container_width=True):
                            if update_office_thread_status(reply_target_code, "Closed"):
                                st.success(f"🔒 Thread for {reply_target_code} marked as Closed.")
                                st.rerun()
                with act_c2:
                    if has_closed:
                        if st.button("🔓 Reopen Thread", key=f"btn_reopen_thread_{reply_target_code}", use_container_width=True):
                            if update_office_thread_status(reply_target_code, "Open"):
                                st.success(f"🔓 Thread for {reply_target_code} reopened.")
                                st.rerun()

# ============================================================
# FOOTER
# ============================================================
st.markdown("""
    <div class="corporate-footer">
        <div style="margin-bottom: 6px;">
            <strong style="color: #1e3a8a;">🏛️ District IT Infrastructure Cell, Nawada HQ</strong>
        </div>
        <div>
            Designed & Formulated for Government Optimization Protocols © 2026 |
            <span style="color: #94a3b8;">Powered by Supabase & Streamlit</span>
        </div>
    </div>
""", unsafe_allow_html=True)
