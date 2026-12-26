import streamlit as st
import base64
import os
import sys
import time


sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from backend import create_user, verify_user

st.set_page_config(
    page_title="DeepScan — Login",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
</style>
""", unsafe_allow_html=True)

def get_base64_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

BG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "image.png")
try:
    bg_base64 = get_base64_image(BG_PATH)
    bg_css = f"url('data:image/png;base64,{bg_base64}')"
except:
    bg_css = "none"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600&display=swap');

* {{ box-sizing: border-box; }}
html, body, [class*="css"] {{ font-family: 'Rajdhani', sans-serif; }}

.block-container {{ padding: 0 !important; max-width: 100% !important; }}
header[data-testid="stHeader"] {{ display: none !important; }}
footer {{ display: none !important; }}
[data-testid="stSidebar"] {{ display: none !important; }}
[data-testid="collapsedControl"] {{ display: none !important; }}

/* ── Background ── */
.stApp {{
    background-image: {bg_css};
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
    min-height: 100vh;
}}

.stApp::before {{
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0, 0, 0, 0.52);
    z-index: 0;
}}

/* ── Header logo ── */
.page-header {{
    padding: 1.2rem 2.5rem;
    position: relative; z-index: 2;
}}
.header-logo {{
    font-family: 'Orbitron', monospace;
    font-weight: 900; font-size: 1.2rem;
    color: #00ff88; letter-spacing: 5px;
    text-shadow: 0 0 10px rgba(0,255,136,0.9),
                 0 0 25px rgba(0,255,136,0.5);
}}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{
    background: rgba(0,8,4,0.6) !important;
    border-bottom: 1px solid rgba(0,255,100,0.2) !important;
    gap: 0 !important;
    border-radius: 4px 4px 0 0 !important;
}}
.stTabs [data-baseweb="tab"] {{
    font-family: 'Orbitron', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 3px !important;
    color: rgba(0,255,136,0.4) !important;
    padding: 0.9rem 2rem !important;
    border: none !important;
    background: transparent !important;
}}
.stTabs [aria-selected="true"] {{
    color: #00ff88 !important;
    border-bottom: 2px solid #00ff88 !important;
    text-shadow: 0 0 10px rgba(0,255,136,0.6) !important;
}}
.stTabs [data-baseweb="tab-panel"] {{
    background: rgba(0,8,4,0.55) !important;
    border: 1px solid rgba(0,255,100,0.2) !important;
    border-top: none !important;
    border-radius: 0 0 8px 8px !important;
    padding: 2rem !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 0 0 40px rgba(0,255,136,0.08) !important;
}}

/* ── Card logo ── */
.card-logo {{ text-align: center; margin-bottom: 1.5rem; }}
.card-eye {{
    font-size: 2.5rem;
    filter: drop-shadow(0 0 15px rgba(0,255,136,0.9));
    display: block; margin-bottom: 0.3rem;
}}
.card-title {{
    font-family: 'Orbitron', monospace;
    font-weight: 900; font-size: 1.8rem;
    color: #00ff88; letter-spacing: 5px;
    text-shadow: 0 0 15px rgba(0,255,136,0.9),
                 0 0 35px rgba(0,255,136,0.4);
}}
.card-tagline {{
    font-family: 'Rajdhani', sans-serif;
    color: rgba(0,255,136,0.35); font-size: 0.75rem;
    letter-spacing: 3px; text-transform: uppercase;
    margin-top: 0.2rem;
}}
.card-divider {{
    border: none; height: 1px;
    background: linear-gradient(90deg, transparent,
                rgba(0,255,100,0.3), transparent);
    margin: 1.2rem 0;
}}

/* ── Input fields ── */
.stTextInput > div > div > input {{
    background: rgba(0, 10, 5, 0.7) !important;
    border: 1px solid rgba(0, 255, 100, 0.25) !important;
    border-radius: 4px !important;
    color: #ffffff !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1rem !important;
    letter-spacing: 1px !important;
    padding: 0.7rem 1rem !important;
}}
.stTextInput > div > div > input:focus {{
    border-color: rgba(0,255,100,0.6) !important;
    box-shadow: 0 0 15px rgba(0,255,136,0.15) !important;
}}
.stTextInput > div > div > input::placeholder {{
    color: rgba(255,255,255,0.2) !important;
}}
.stTextInput label {{
    font-family: 'Orbitron', monospace !important;
    font-size: 0.62rem !important;
    letter-spacing: 2px !important;
    color: rgba(0,255,136,0.5) !important;
    text-transform: uppercase !important;
}}

/* ── Buttons ── */
.stButton > button {{
    width: 100% !important;
    background: rgba(0, 30, 15, 0.8) !important;
    border: 1px solid rgba(0, 255, 100, 0.5) !important;
    border-radius: 4px !important;
    color: #00ff88 !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    letter-spacing: 3px !important;
    padding: 0.8rem !important;
    text-transform: uppercase !important;
    box-shadow: 0 0 15px rgba(0,255,136,0.1) !important;
    margin-top: 0.5rem !important;
}}
.stButton > button:hover {{
    background: rgba(0, 50, 25, 0.9) !important;
    box-shadow: 0 0 25px rgba(0,255,136,0.25) !important;
    border-color: rgba(0,255,100,0.8) !important;
}}

/* ── Messages ── */
.msg-error {{
    font-family: 'Rajdhani', sans-serif;
    color: #ff1e50; font-size: 0.9rem;
    letter-spacing: 1px; text-align: center;
    padding: 0.6rem;
    border: 1px solid rgba(255,30,80,0.3);
    border-radius: 4px;
    background: rgba(255,30,80,0.06);
    margin-top: 0.5rem;
}}
.msg-success {{
    font-family: 'Rajdhani', sans-serif;
    color: #00ff88; font-size: 0.9rem;
    letter-spacing: 1px; text-align: center;
    padding: 0.6rem;
    border: 1px solid rgba(0,255,136,0.3);
    border-radius: 4px;
    background: rgba(0,255,136,0.05);
    margin-top: 0.5rem;
}}
.msg-info {{
    font-family: 'Rajdhani', sans-serif;
    color: rgba(0,255,136,0.5); font-size: 0.8rem;
    letter-spacing: 1px; text-align: center;
    margin-top: 0.8rem;
}}

/* ── Footer ── */
.page-footer {{
    text-align: center;
    color: rgba(0,255,136,0.15);
    font-size: 0.6rem;
    font-family: 'Orbitron', monospace;
    letter-spacing: 2px; padding: 1.5rem;
    text-transform: uppercase;
    position: relative; z-index: 2;
}}
</style>
""", unsafe_allow_html=True)

# SESSION STATE
if "logged_in"     not in st.session_state: st.session_state.logged_in     = False
if "current_user"  not in st.session_state: st.session_state.current_user  = ""
if "user_role"     not in st.session_state: st.session_state.user_role     = "user"
if "user_email"    not in st.session_state: st.session_state.user_email    = ""

# IF ALREADY LOGGED IN → redirect
if st.session_state.logged_in:
    st.switch_page("pages/streamlit_app.py")

# UI
st.markdown("""
<div class="page-header">
    <div class="header-logo">⬡ DEEPSCAN</div>
</div>
""", unsafe_allow_html=True)

_, center, _ = st.columns([1, 1.2, 1])

with center:
    st.markdown("""
    <div class="card-logo">
        <span class="card-eye">👁️</span>
        <div class="card-title">DEEPSCAN</div>
        <div class="card-tagline">AI Image Detection System</div>
    </div>
    <hr class="card-divider">
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(["⬡  LOGIN", "⬡  SIGN UP"])

    # ── LOGIN TAB ──
    with login_tab:
        l_user = st.text_input("Username", placeholder="Enter username", key="l_user")
        l_pass = st.text_input("Password", placeholder="Enter password",
                               type="password", key="l_pass")

        if st.button("⬡  ACCESS SYSTEM", key="login_btn"):
            if not l_user or not l_pass:
                st.markdown('<div class="msg-error">⚠ CREDENTIALS REQUIRED</div>',
                           unsafe_allow_html=True)
            else:
                ok, result = verify_user(l_user, l_pass)
                if ok:
                    st.session_state.logged_in    = True
                    st.session_state.current_user = result["username"]
                    st.session_state.user_role    = result["role"]
                    st.session_state.user_email   = result["email"]
                    st.markdown('<div class="msg-success">✓ ACCESS GRANTED — LAUNCHING...</div>',
                               unsafe_allow_html=True)
                    time.sleep(1)
                    st.switch_page("pages/streamlit_app.py")
                else:
                    st.markdown(f'<div class="msg-error">⚠ {result}</div>',
                               unsafe_allow_html=True)

        st.markdown('<div class="msg-info">Default: admin / deepscan</div>',
                   unsafe_allow_html=True)

    # ── SIGNUP TAB ──
    with signup_tab:
        s_user    = st.text_input("Choose Username", placeholder="Enter username",
                                  key="s_user")
        s_email   = st.text_input("Email", placeholder="Enter your email",
                                  key="s_email")
        s_pass    = st.text_input("Choose Password", placeholder="Min 6 characters",
                                  type="password", key="s_pass")
        s_confirm = st.text_input("Confirm Password", placeholder="Re-enter password",
                                  type="password", key="s_confirm")

        if st.button("⬡  CREATE ACCOUNT", key="signup_btn"):
            if not all([s_user, s_email, s_pass, s_confirm]):
                st.markdown('<div class="msg-error">⚠ ALL FIELDS REQUIRED</div>',
                           unsafe_allow_html=True)
            elif len(s_pass) < 6:
                st.markdown('<div class="msg-error">⚠ PASSWORD TOO SHORT — MIN 6 CHARS</div>',
                           unsafe_allow_html=True)
            elif s_pass != s_confirm:
                st.markdown('<div class="msg-error">⚠ PASSWORDS DO NOT MATCH</div>',
                           unsafe_allow_html=True)
            else:
                ok, msg = create_user(s_user, s_email, s_pass)
                if ok:
                    st.markdown('<div class="msg-success">✓ ACCOUNT CREATED — PLEASE LOGIN</div>',
                               unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="msg-error">⚠ {msg}</div>',
                               unsafe_allow_html=True)

st.markdown(
    '<div class="page-footer">DeepScan v1.0 · Secure Access · SQLite Backend</div>',
    unsafe_allow_html=True
)