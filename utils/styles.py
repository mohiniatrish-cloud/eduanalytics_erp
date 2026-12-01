import streamlit as st

def apply_modern_ui():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

/* 1. Base Canvas & Typography */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    letter-spacing: -0.02em;
    color: #F8FAFC !important;
}
.stApp {
    background: radial-gradient(circle at top right, #161E3A 0%, #0B1020 55%, #080C18 100%);
}

/* 2. Hide Streamlit Prototype Chrome */
.stAppDeployButton, footer {
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
}
.block-container {
    padding-top: 1.6rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1380px;
}

/* 3. Sidebar Styling (Dark Rail + Purple Glow Active Pill) */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F1528 0%, #0A0F1E 100%) !important;
    border-right: 1px solid rgba(148, 163, 184, 0.12);
}
section[data-testid="stSidebar"] a {
    border-radius: 10px !important;
    padding: 0.55rem 0.85rem !important;
    margin-bottom: 4px;
    transition: all 0.2s ease;
}
section[data-testid="stSidebar"] a span {
    color: #94A3B8 !important;
    font-weight: 500;
}
section[data-testid="stSidebar"] a:hover {
    background: rgba(99, 102, 241, 0.12) !important;
}
section[data-testid="stSidebar"] a:hover span {
    color: #F8FAFC !important;
}
section[data-testid="stSidebar"] a[aria-current="page"] {
    background: linear-gradient(90deg, #6366F1 0%, #8B5CF6 100%) !important;
    box-shadow: 0 4px 18px rgba(99, 102, 241, 0.42);
}
section[data-testid="stSidebar"] a[aria-current="page"] span {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(244, 63, 94, 0.12) !important;
    color: #FDA4AF !important;
    border: 1px solid rgba(244, 63, 94, 0.28) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: #F43F5E !important;
    color: #FFFFFF !important;
    border-color: #F43F5E !important;
}

/* 4. Glassmorphism Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(19, 26, 48, 0.78) !important;
    backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.14) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25);
    transition: border-color 0.2s ease, transform 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(99, 102, 241, 0.35) !important;
}

/* 5. Header Bar */
.exec-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.4rem;
    flex-wrap: wrap;
    gap: 1rem;
}
.exec-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.75rem;
    font-weight: 800;
    color: #F8FAFC;
    margin: 0;
    line-height: 1.2;
}
.exec-sub {
    font-size: 0.9rem;
    color: #94A3B8;
    margin-top: 4px;
}
.live-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #34D399;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
}
.live-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 10px #10B981;
}

/* 6. Glowing KPI Cards with Mini Sparkline Wave */
.glass-kpi {
    position: relative;
    overflow: hidden;
    background: linear-gradient(145deg, rgba(22, 30, 56, 0.92) 0%, rgba(15, 21, 40, 0.92) 100%);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 16px;
    padding: 1.15rem 1.25rem 0.6rem 1.25rem;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
    transition: transform 0.2s ease, border-color 0.2s ease;
    margin-bottom: 0.5rem;
}
.glass-kpi:hover {
    transform: translateY(-3px);
}
.kpi-blue { border-top: 2px solid #3B82F6; }
.kpi-rose { border-top: 2px solid #F43F5E; }
.kpi-purple { border-top: 2px solid #A855F7; }
.kpi-emerald { border-top: 2px solid #10B981; }

.kpi-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
}
.kpi-label {
    font-size: 0.82rem;
    font-weight: 500;
    color: #94A3B8;
}
.kpi-num {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.85rem;
    font-weight: 800;
    color: #F8FAFC;
    margin: 4px 0 2px 0;
    line-height: 1.15;
}
.kpi-delta {
    font-size: 0.78rem;
    font-weight: 600;
}
.kpi-icon-box {
    width: 40px;
    height: 40px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.kpi-spark {
    margin: 6px -1.25rem -0.6rem -1.25rem;
    line-height: 0;
}

/* 7. At-Risk Student Rows & Subject Progress Bars */
.card-title-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
}
.card-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.02rem;
    font-weight: 700;
    color: #F8FAFC;
}
.risk-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.65rem 0.5rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.1);
    gap: 12px;
}
.risk-row:last-child { border-bottom: none; }
.avatar-circle {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.8rem;
    font-weight: 700;
    color: #FFFFFF;
    flex-shrink: 0;
}
.risk-info { flex: 1; min-width: 0; }
.risk-name { font-size: 0.88rem; font-weight: 600; color: #F1F5F9; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.risk-meta { font-size: 0.75rem; color: #94A3B8; }
.bar-wrap { width: 115px; flex-shrink: 0; }
.bar-label { display: flex; justify-content: space-between; font-size: 0.72rem; color: #CBD5E1; margin-bottom: 4px; }
.bar-track { height: 6px; background: rgba(148, 163, 184, 0.16); border-radius: 999px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 999px; }

/* 8. Sidebar Brand & User Profile Card */
.brand-box {
    display: flex;
    align-items: center;
    gap: 11px;
    padding: 0.35rem 0 1.2rem 0;
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    margin-bottom: 1rem;
}
.brand-logo {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #6366F1, #8B5CF6);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
}
.user-card {
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 12px;
    padding: 0.75rem 0.85rem;
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 0.75rem;
}
</style>
""", unsafe_allow_html=True)