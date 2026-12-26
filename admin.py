import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime, timedelta

# ── Import SQLite backend ──
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from backend import (get_stats, get_all_users, get_all_scans,
                     delete_user, delete_scan, clear_all_scans,
                     get_scans_last_7_days, search_scans,
                     get_scans_per_user, verify_user)

st.set_page_config(
    page_title="DeepScan Admin",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.block-container { padding: 0 !important; max-width: 100% !important; }
header[data-testid="stHeader"] { display: none !important; }
footer { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }

.stApp {
    background: #0d0f14;
    min-height: 100vh;
}

/* ── Admin Header ── */
.admin-header {
    display: flex; align-items: center;
    justify-content: space-between;
    padding: 1.2rem 2rem;
    background: #131720;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.admin-logo {
    display: flex; align-items: center; gap: 0.8rem;
}
.admin-icon {
    width: 42px; height: 42px;
    background: linear-gradient(135deg, #00e5a0, #4f8ef7);
    border-radius: 12px;
    display: flex; align-items: center;
    justify-content: center; font-size: 1.2rem;
}
.admin-title { font-size: 1rem; font-weight: 700; color: #e8eaf0; }
.admin-sub {
    font-size: 0.65rem; color: #8892a4;
    letter-spacing: 2px; text-transform: uppercase;
}

/* ── Stat cards ── */
.stat-card {
    background: #1a1f2e;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1.2rem 1rem;
    text-align: center;
}
.stat-icon { font-size: 1.8rem; margin-bottom: 0.4rem; }
.stat-value { font-size: 1.8rem; font-weight: 700; color: #e8eaf0; }
.stat-label {
    font-size: 0.65rem; letter-spacing: 1.5px;
    color: #8892a4; text-transform: uppercase;
    margin-top: 0.3rem;
}

/* ── Section header ── */
.section-header {
    padding: 1rem 0 0.5rem;
    border-left: 3px solid #00e5a0;
    padding-left: 0.8rem;
    margin-bottom: 1rem;
}
.section-title { font-size: 0.95rem; font-weight: 600; color: #e8eaf0; }
.section-sub {
    font-size: 0.7rem; color: #8892a4;
    letter-spacing: 1.5px; text-transform: uppercase;
}

/* ── Badge ── */
.badge-fake {
    background: rgba(255,77,109,0.15);
    color: #ff4d6d;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    font-size: 0.75rem; font-weight: 600;
}
.badge-real {
    background: rgba(0,229,160,0.15);
    color: #00e5a0;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    font-size: 0.75rem; font-weight: 600;
}
.badge-admin {
    background: rgba(79,142,247,0.15);
    color: #4f8ef7;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    font-size: 0.75rem; font-weight: 600;
}
.badge-user {
    background: rgba(167,139,250,0.15);
    color: #a78bfa;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    font-size: 0.75rem; font-weight: 600;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #131720 !important;
    border-bottom: 1px solid rgba(255,255,255,0.06) !important;
    padding: 0 2rem !important;
    gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    font-size: 0.85rem !important;
    color: #8892a4 !important;
    padding: 0.8rem 1.2rem !important;
    border: none !important;
    background: transparent !important;
    border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #e8eaf0 !important;
    background: rgba(0,229,160,0.08) !important;
    border-bottom: 2px solid #00e5a0 !important;
}
.stTabs [data-baseweb="tab-panel"] {
    padding: 2rem !important;
    background: #0d0f14 !important;
}

/* ── Table styling ── */
.dataframe { background: #1a1f2e !important; color: #e8eaf0 !important; }

/* ── Login box ── */
.login-wrapper {
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    min-height: 10vh;
}
.login-icon-big {
    font-size: 4rem;
    filter: drop-shadow(0 0 20px rgba(0,229,160,0.5));
    margin-bottom: 1rem;
}
.login-title-big {
    font-size: 2rem; font-weight: 700;
    color: #e8eaf0; margin-bottom: 0.3rem;
    text-align: center;
}
.login-sub-big {
    font-size: 0.75rem; letter-spacing: 3px;
    color: #8892a4; margin-bottom: 2rem;
    text-transform: uppercase; text-align: center;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, rgba(0,229,160,0.1), rgba(79,142,247,0.1)) !important;
    border: 1px solid rgba(0,229,160,0.3) !important;
    border-radius: 8px !important;
    color: #00e5a0 !important;
    font-weight: 600 !important;
}
.stButton > button:hover {
    border-color: rgba(0,229,160,0.6) !important;
    box-shadow: 0 0 15px rgba(0,229,160,0.2) !important;
}

.stTextInput > div > div > input {
    background: #1a1f2e !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 8px !important;
    color: #e8eaf0 !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(0,229,160,0.4) !important;
}
</style>
""", unsafe_allow_html=True)


if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# LOGIN PAGE
if not st.session_state.admin_logged_in:

    st.markdown('<div class="login-wrapper">', unsafe_allow_html=True)

    _, center, _ = st.columns([1, 1.2, 1])
    with center:
        st.markdown("""
        <div style="text-align:center; margin-bottom:2rem;">
            <div style="width:72px;height:72px;background:linear-gradient(135deg,#00e5a0,#4f8ef7);
            border-radius:20px;display:flex;align-items:center;justify-content:center;
            font-size:2rem;margin:0 auto 1rem;box-shadow:0 0 40px rgba(0,229,160,0.3);">🛡️</div>
            <div style="font-size:2rem;font-weight:700;color:#e8eaf0;margin-bottom:0.3rem;">Admin Panel</div>
            <div style="font-size:0.75rem;letter-spacing:3px;color:#8892a4;text-transform:uppercase;">
                DeepScan · Backend Dashboard
            </div>
        </div>
        """, unsafe_allow_html=True)

        a_user = st.text_input("Username", placeholder="Enter admin username", key="a_user")
        a_pass = st.text_input("Password", placeholder="Enter admin password",
                               type="password", key="a_pass")

        if st.button("🔓  Unlock Dashboard →", key="admin_login"):
            if not a_user or not a_pass:
                st.error("⚠ Credentials required")
            else:
                ok, result = verify_user(a_user, a_pass)
                if ok and result["role"] == "admin":
                    st.session_state.admin_logged_in = True
                    st.rerun()
                elif ok and result["role"] != "admin":
                    st.error("⚠ Admin access required")
                else:
                    st.error(f"⚠ {result}")

        st.markdown('<div style="text-align:center;color:#4a5568;font-size:0.8rem;margin-top:0.5rem;">Default: admin / deepscan</div>',
                   unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# DASHBOARD
# ── Header ──
col_h1, col_h2 = st.columns([6, 1])
with col_h1:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:0.8rem;
    padding:1.2rem 2rem;background:#131720;
    border-bottom:1px solid rgba(255,255,255,0.06);">
        <div style="width:42px;height:42px;
        background:linear-gradient(135deg,#00e5a0,#4f8ef7);
        border-radius:12px;display:flex;align-items:center;
        justify-content:center;font-size:1.2rem;">🛡️</div>
        <div>
            <div style="font-size:1rem;font-weight:700;color:#e8eaf0;">DeepScan Admin</div>
            <div style="font-size:0.65rem;color:#8892a4;letter-spacing:2px;text-transform:uppercase;">Backend Dashboard</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_h2:
    st.markdown("<div style='padding:1rem 1rem 0;'>", unsafe_allow_html=True)
    if st.button("🔒 Lock", key="lock_btn"):
        st.session_state.admin_logged_in = False
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ── Load data ──
stats   = get_stats()
users   = get_all_users()
scans   = get_all_scans()
days    = get_scans_last_7_days()
per_user = get_scans_per_user()

# ── Tabs ──
overview_tab, users_tab, scans_tab, search_tab = st.tabs([
    "📊  Overview", "👥  Users", "🔍  Scans", "🔎  Search"
])


# OVERVIEW TAB
with overview_tab:
    st.markdown("<div style='padding:1.5rem 0 0;'>", unsafe_allow_html=True)

    
    c1,c2,c3,c4,c5,c6,c7,c8 = st.columns(8)
    with c1:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">📁</div>
            <div class="stat-value">{stats['total_scans']}</div>
            <div class="stat-label">Total Scans</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">🤖</div>
            <div class="stat-value">{stats['fake_detected']}</div>
            <div class="stat-label">AI Detected</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">✅</div>
            <div class="stat-value">{stats['real_detected']}</div>
            <div class="stat-label">Real Images</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">👤</div>
            <div class="stat-value">{stats['total_users']}</div>
            <div class="stat-label">Users</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">📅</div>
            <div class="stat-value">{stats['today_scans']}</div>
            <div class="stat-label">Today</div>
        </div>""", unsafe_allow_html=True)
    with c6:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">🎯</div>
            <div class="stat-value">{stats['avg_confidence']}%</div>
            <div class="stat-label">Avg Confidence</div>
        </div>""", unsafe_allow_html=True)
    with c7:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">📈</div>
            <div class="stat-value">{stats['model_accuracy']}</div>
            <div class="stat-label">Model Accuracy</div>
        </div>""", unsafe_allow_html=True)
    with c8:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">💬</div>
            <div class="stat-value">{stats['total_scans']}</div>
            <div class="stat-label">Feedbacks</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)



    st.markdown("""
    <div class="section-header" style="border-left-color:#ff9f43;">
        <div class="section-title">⚡ Recent Activity</div>
        <div class="section-sub">Latest Scans Across All Users</div>
    </div>""", unsafe_allow_html=True)

    if scans:
        recent = scans[:10]
        for s in recent:
            badge = f'<span class="badge-fake">🤖 AI</span>' if s["label"] == "FAKE" \
                    else f'<span class="badge-real">📷 REAL</span>'
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:1rem;
            padding:0.7rem 1rem;border-bottom:1px solid rgba(255,255,255,0.04);
            background:#1a1f2e;border-radius:8px;margin-bottom:0.4rem;">
                {badge}
                <span style="flex:1;color:#e8eaf0;font-size:0.85rem;">{s['filename']}</span>
                <span style="color:#8892a4;font-size:0.75rem;">@{s['username']}</span>
                <span style="color:#8892a4;font-size:0.75rem;">{s['confidence']}%</span>
                <span style="color:#4a5568;font-size:0.7rem;">{s['timestamp']}</span>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center;color:#4a5568;letter-spacing:2px;
        padding:2rem;text-transform:uppercase;font-size:0.8rem;">
        No Recent Activity</div>""", unsafe_allow_html=True)


# USERS TAB
with users_tab:
    st.markdown(f"""
    <div style="display:flex;justify-content:space-between;align-items:center;padding:1rem 0;">
        <div class="section-title">👥 Registered Users</div>
        <div style="color:#8892a4;font-size:0.8rem;">{len(users)} users total</div>
    </div>""", unsafe_allow_html=True)

    if users:
        for u in users:
            scans_count = per_user.get(u["username"], 0)
            role_badge = f'<span class="badge-admin">admin</span>' \
                        if u["role"] == "admin" \
                        else f'<span class="badge-user">user</span>'

            col_u, col_del = st.columns([8, 1])
            with col_u:
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:1.5rem;
                padding:0.9rem 1rem;background:#1a1f2e;
                border:1px solid rgba(255,255,255,0.06);
                border-radius:10px;margin-bottom:0.5rem;">
                    <span style="font-weight:600;color:#e8eaf0;min-width:120px;">
                        👤 {u['username']}
                    </span>
                    <span style="color:#8892a4;flex:1;">{u['email']}</span>
                    {role_badge}
                    <span style="color:#8892a4;font-size:0.75rem;">
                        🔍 {scans_count} scans
                    </span>
                    <span style="color:#4a5568;font-size:0.7rem;">
                        {u.get('created_at','')[:10]}
                    </span>
                </div>""", unsafe_allow_html=True)

            with col_del:
                if u["username"] != "admin":
                    if st.button("🗑", key=f"del_user_{u['username']}",
                                help=f"Delete {u['username']}"):
                        ok, msg = delete_user(u["username"])
                        if ok:
                            st.success(f"✅ {u['username']} deleted")
                            st.rerun()
    else:
        st.info("No users found")


# SCANS TAB
with scans_tab:
    col_s1, col_s2 = st.columns([6, 1])
    with col_s1:
        st.markdown(f"""
        <div style="padding:1rem 0;">
            <span class="section-title">🔍 All Scans</span>
            <span style="color:#8892a4;font-size:0.8rem;margin-left:1rem;">
                {len(scans)} total
            </span>
        </div>""", unsafe_allow_html=True)
    with col_s2:
        if st.button("🗑 Clear All", key="clear_all"):
            clear_all_scans()
            st.success("✅ All scans cleared!")
            st.rerun()

    if scans:
        for s in scans:
            badge = f'<span class="badge-fake">🤖 AI</span>' \
                    if s["label"] == "FAKE" \
                    else f'<span class="badge-real">📷 REAL</span>'

            col_sc, col_sd = st.columns([8, 1])
            with col_sc:
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:1rem;
                padding:0.7rem 1rem;background:#1a1f2e;
                border:1px solid rgba(255,255,255,0.06);
                border-radius:10px;margin-bottom:0.4rem;">
                    <span style="color:#4a5568;font-size:0.7rem;min-width:60px;">
                        {s['id']}
                    </span>
                    {badge}
                    <span style="flex:1;color:#e8eaf0;font-size:0.85rem;">
                        {s['filename']}
                    </span>
                    <span style="color:#8892a4;font-size:0.75rem;">
                        @{s['username']}
                    </span>
                    <span style="color:#00e5a0;font-size:0.8rem;font-weight:600;">
                        {s['confidence']}%
                    </span>
                    <span style="color:#4a5568;font-size:0.7rem;">
                        {s['timestamp']}
                    </span>
                </div>""", unsafe_allow_html=True)

            with col_sd:
                if st.button("🗑", key=f"del_scan_{s['id']}"):
                    delete_scan(s["id"])
                    st.rerun()
    else:
        st.info("No scans yet")


# SEARCH TAB
with search_tab:
    st.markdown("<div style='padding:1rem 0 0.5rem;'>", unsafe_allow_html=True)
    query = st.text_input("🔎 Search",
                          placeholder="Search by username, filename, or result (FAKE/REAL)...",
                          key="search_query")

    if query:
        results = search_scans(query)
        st.markdown(f"<div style='color:#8892a4;font-size:0.8rem;margin-bottom:1rem;'>"
                   f"{len(results)} results found</div>", unsafe_allow_html=True)

        if results:
            for s in results:
                badge = f'<span class="badge-fake">🤖 AI</span>' \
                        if s["label"] == "FAKE" \
                        else f'<span class="badge-real">📷 REAL</span>'
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:1rem;
                padding:0.7rem 1rem;background:#1a1f2e;
                border:1px solid rgba(255,255,255,0.06);
                border-radius:10px;margin-bottom:0.4rem;">
                    <span style="color:#4a5568;font-size:0.7rem;min-width:60px;">
                        {s['id']}
                    </span>
                    {badge}
                    <span style="flex:1;color:#e8eaf0;font-size:0.85rem;">
                        {s['filename']}
                    </span>
                    <span style="color:#8892a4;font-size:0.75rem;">
                        @{s['username']}
                    </span>
                    <span style="color:#00e5a0;font-size:0.8rem;font-weight:600;">
                        {s['confidence']}%
                    </span>
                    <span style="color:#4a5568;font-size:0.7rem;">
                        {s['timestamp']}
                    </span>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No results found")
    else:
        st.markdown("""
        <div style="text-align:center;color:#4a5568;
        padding:3rem;border:1px dashed rgba(255,255,255,0.06);
        border-radius:12px;font-size:0.85rem;">
        Enter a search query above to find scans
        </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)