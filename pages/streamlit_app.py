import streamlit as st
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import numpy as np
import base64
import os
import sys

# ── Import SQLite backend ──
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import save_scan

st.set_page_config(
    page_title="DeepScan",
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

BG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "image.png")
try:
    bg_base64 = get_base64_image(BG_PATH)
    bg_css = f"url('data:image/png;base64,{bg_base64}')"
except:
    bg_css = "none"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600&display=swap');

html, body, [class*="css"] {{ font-family: 'Rajdhani', sans-serif; }}

.block-container {{ padding: 0 !important; margin: 0 !important; max-width: 100% !important; }}
header[data-testid="stHeader"] {{ display: none !important; }}
footer {{ display: none !important; }}
[data-testid="stSidebar"] {{ display: none !important; }}
[data-testid="collapsedControl"] {{ display: none !important; }}

/* ── Same background as login ── */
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
    background: rgba(0, 0, 0, 0.60);
    z-index: 0;
}}

.stApp::after {{
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background-image:
        linear-gradient(rgba(0,255,136,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,255,136,0.03) 1px, transparent 1px);
    background-size: 50px 50px;
    pointer-events: none;
    z-index: 0;
}}

/* ── Top logo ── */
.top-logo {{
    padding: 1.2rem 2.5rem;
    font-family: 'Orbitron', monospace;
    font-weight: 900; font-size: 1.8rem;
    color: #00ff88; letter-spacing: 5px;
    text-shadow: 0 0 10px rgba(0,255,136,0.9),
                 0 0 25px rgba(0,255,136,0.5);
    position: relative; z-index: 2;
    display: flex; justify-content: space-between; align-items: center;
}}

.top-user {{
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.85rem; color: rgba(0,255,136,0.5);
    letter-spacing: 2px;
}}

/* ── Hero ── */
.hero {{
    text-align: center;
    padding: 1.5rem 2rem 2rem;
    position: relative; z-index: 2;
}}
.main-title {{
    font-family: 'Orbitron', monospace;
    font-weight: 900; font-size: 2.2rem;
    color: #ffffff;
    text-shadow: 0 0 20px rgba(0,255,136,0.8),
                 0 0 40px rgba(0,255,136,0.4);
    letter-spacing: 2px; margin-bottom: 0.5rem;
}}
.eye-icon {{
    font-size: 3.5rem; display: block; margin: 0.5rem 0;
    filter: drop-shadow(0 0 20px rgba(0,255,136,0.9));
}}
.sub-title {{
    color: rgba(0,255,136,0.5); font-size: 0.95rem;
    letter-spacing: 3px; text-transform: uppercase; margin-bottom: 1.5rem;
}}

/* ── Upload area ── */
div[data-testid="stFileUploader"] {{
    background: rgba(0,10,5,0.6) !important;
    border: 1px solid rgba(0,255,100,0.25) !important;
    border-radius: 4px !important;
    box-shadow: 0 0 20px rgba(0,255,136,0.05) !important;
    position: relative; z-index: 2;
}}

/* ── Result boxes ── */
.result-box {{
    border-radius: 4px; padding: 1.5rem;
    text-align: center; margin-bottom: 1.5rem;
    position: relative; z-index: 2;
}}
.result-fake {{
    background: rgba(255,30,80,0.1);
    border: 1px solid rgba(255,30,80,0.5);
    box-shadow: 0 0 30px rgba(255,30,80,0.15);
    backdrop-filter: blur(8px);
}}
.result-real {{
    background: rgba(0,255,136,0.06);
    border: 1px solid rgba(0,255,136,0.4);
    box-shadow: 0 0 30px rgba(0,255,136,0.15);
    backdrop-filter: blur(8px);
}}
.result-label {{
    font-family: 'Orbitron', monospace;
    font-weight: 900; font-size: 1.6rem;
    margin-bottom: 0.4rem; letter-spacing: 3px;
}}
.result-fake .result-label {{
    color: #ff1e50;
    text-shadow: 0 0 20px rgba(255,30,80,0.8);
}}
.result-real .result-label {{
    color: #00ff88;
    text-shadow: 0 0 20px rgba(0,255,136,0.8);
}}
.result-confidence {{
    font-family: 'Rajdhani', sans-serif;
    font-size: 1rem; letter-spacing: 2px;
    color: rgba(255,255,255,0.5);
}}

/* ── Probability ── */
.prob-label {{
    font-family: 'Orbitron', monospace;
    font-size: 0.65rem; letter-spacing: 2px;
    color: rgba(255,255,255,0.35);
    margin-bottom: 0.3rem; text-transform: uppercase;
}}
.prob-value-fake {{
    font-family: 'Orbitron', monospace;
    font-size: 1.3rem; font-weight: 700;
    color: #ff1e50;
    text-shadow: 0 0 10px rgba(255,30,80,0.6);
    margin-bottom: 1rem;
}}
.prob-value-real {{
    font-family: 'Orbitron', monospace;
    font-size: 1.3rem; font-weight: 700;
    color: #00ff88;
    text-shadow: 0 0 10px rgba(0,255,136,0.6);
}}

/* ── Divider ── */
.glowing-divider {{
    border: none; height: 1px;
    background: linear-gradient(90deg, transparent,
                rgba(0,255,136,0.4), transparent);
    margin: 1.2rem 0;
    position: relative; z-index: 2;
}}

/* ── Placeholder ── */
.placeholder-box {{
    text-align: center; padding: 4rem 2rem;
    border: 1px dashed rgba(0,255,136,0.15);
    border-radius: 4px;
    background: rgba(0,8,4,0.5);
    backdrop-filter: blur(8px);
    margin: 0 3rem;
    position: relative; z-index: 2;
}}
.placeholder-text {{
    font-family: 'Rajdhani', sans-serif;
    font-size: 1rem; color: rgba(0,255,136,0.3);
    letter-spacing: 3px; text-transform: uppercase;
    margin-top: 1rem;
}}

div[data-testid="column"] {{
    position: relative; z-index: 2;
}}

/* ── Footer ── */
.footer {{
    text-align: center; color: rgba(0,255,136,0.2);
    font-size: 0.65rem; font-family: 'Orbitron', monospace;
    letter-spacing: 2px; padding: 2rem; text-transform: uppercase;
    border-top: 1px solid rgba(0,255,136,0.08);
    margin-top: 2rem; position: relative; z-index: 2;
}}

h3 {{
    font-family: 'Orbitron', monospace !important;
    font-size: 0.8rem !important; letter-spacing: 3px !important;
    color: rgba(255,255,255,0.4) !important; text-transform: uppercase;
}}

/* ── Logout button ── */
.stButton > button {{
    background: rgba(0,30,15,0.8) !important;
    border: 1px solid rgba(0,255,100,0.3) !important;
    border-radius: 4px !important; color: #00ff88 !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.7rem !important; letter-spacing: 2px !important;
    padding: 0.4rem 0.8rem !important;
}}
</style>
""", unsafe_allow_html=True)

# CHECK LOGIN
if not st.session_state.get("logged_in", False):
    st.switch_page("login.py")


from pathlib import Path
MODEL_PATH = Path(__file__).resolve().parent.parent / "best_model.pth"
IMG_SIZE    = 64
CLASS_NAMES = ['FAKE', 'REAL']
DEVICE      = torch.device("cuda" if torch.cuda.is_available() else "cpu")
USERNAME    = st.session_state.get("current_user", "guest")


@st.cache_resource
def load_model():
    model = models.resnet18(weights=None)
    model.fc = nn.Sequential(
        nn.Dropout(0.4),
        nn.Linear(model.fc.in_features, 2)
    )
    state_dict = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=True)
    model.load_state_dict(state_dict)
    model.to(DEVICE)
    model.eval()
    return model


center_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
])
augment_transform = transforms.Compose([
    transforms.Resize((80, 80)),
    transforms.RandomCrop(IMG_SIZE),
    transforms.RandomHorizontalFlip(),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5]),
])

def predict(model, image):
    preds = []
    for i in range(7):
        t = center_transform if i == 0 else augment_transform
        tensor = t(image).unsqueeze(0).to(DEVICE)
        with torch.no_grad():
            out   = model(tensor)
            probs = torch.softmax(out, dim=1)[0]
            preds.append(probs.cpu().numpy())
    avg  = np.mean(preds, axis=0)
    pred = np.argmax(avg)
    return CLASS_NAMES[pred], float(avg[0]), float(avg[1])


# UI
col_logo, col_logout = st.columns([8, 1])
with col_logo:
    st.markdown(f"""
    <div class="top-logo">
        <span>⬡ DEEPSCAN</span>
        <span class="top-user">👤 {USERNAME}</span>
    </div>
    """, unsafe_allow_html=True)

with col_logout:
    st.markdown("<div style='padding:1.2rem 1rem 0;'>", unsafe_allow_html=True)
    if st.button("⬡ LOGOUT"):
        st.session_state.logged_in    = False
        st.session_state.current_user = ""
        st.session_state.user_role    = "user"
        st.switch_page("login.py")
    st.markdown("</div>", unsafe_allow_html=True)


st.markdown("""
<div class="hero">
    <div class="main-title">DETECT THE INVISIBLE DIFFERENCE</div>
    <span class="eye-icon">👁️</span>
    <div class="sub-title">Detect AI Generated · Synthetic · Deepfake</div>
</div>
""", unsafe_allow_html=True)

with st.spinner("Initializing neural network..."):
    model = load_model()


_, mid_col, _ = st.columns([1, 3, 1])
with mid_col:
    uploaded_file = st.file_uploader(
        "DROP YOUR IMAGE HERE",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="visible"
    )

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")

    with st.spinner("🔍 Scanning for AI signatures..."):
        label, fake_prob, real_prob = predict(model, image)

        
        try:
            save_scan(
                username   = USERNAME,
                filename   = uploaded_file.name,
                label      = label,
                fake_prob  = round(fake_prob * 100, 2),
                real_prob  = round(real_prob * 100, 2),
                confidence = round(max(fake_prob, real_prob) * 100, 2)
            )
        except Exception as e:
            pass  

    confidence = max(fake_prob, real_prob) * 100
    fake_pct   = fake_prob * 100
    real_pct   = real_prob * 100

    st.markdown('<hr class="glowing-divider">', unsafe_allow_html=True)

    
    img_col, res_col = st.columns([1, 1], gap="medium")

    with img_col:
        st.markdown("<div style='padding:1rem 2rem 1rem 3rem;position:relative;z-index:2;'>",
                   unsafe_allow_html=True)
        st.image(image, caption="UPLOADED IMAGE", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with res_col:
        st.markdown("<div style='padding:1rem 3rem 1rem 2rem;position:relative;z-index:2;'>",
                   unsafe_allow_html=True)

        
        if label == "FAKE":
            st.markdown(f"""
            <div class="result-box result-fake">
                <div class="result-label">⚠ AI DETECTED</div>
                <div class="result-confidence">CONFIDENCE: {confidence:.1f}%</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="result-box result-real">
                <div class="result-label">✓ HUMAN ORIGIN</div>
                <div class="result-confidence">CONFIDENCE: {confidence:.1f}%</div>
            </div>""", unsafe_allow_html=True)

        st.markdown('<hr class="glowing-divider">', unsafe_allow_html=True)
        st.markdown("### PROBABILITY SCAN")

        st.markdown('<div class="prob-label">⚠ AI Generated</div>', unsafe_allow_html=True)
        st.progress(float(fake_prob))
        st.markdown(f'<div class="prob-value-fake">{fake_pct:.1f}%</div>',
                   unsafe_allow_html=True)

        st.markdown('<div class="prob-label">✓ Human Origin</div>', unsafe_allow_html=True)
        st.progress(float(real_prob))
        st.markdown(f'<div class="prob-value-real">{real_pct:.1f}%</div>',
                   unsafe_allow_html=True)

        st.markdown('<hr class="glowing-divider">', unsafe_allow_html=True)

        with st.expander("◈  TECHNICAL ANALYSIS"):
            st.markdown(f"""
            | PARAMETER | VALUE |
            |-----------|-------|
            | Neural Network | ResNet18 |
            | Training Data | CIFAKE + Custom |
            | Input Resolution | {IMG_SIZE}×{IMG_SIZE}px |
            | Inference Passes | 7 |
            | Processing Unit | {str(DEVICE).upper()} |
            | Logged As | {USERNAME} |
            | AI Probability | {fake_pct:.2f}% |
            | Human Probability | {real_pct:.2f}% |
            | Verdict | **{"⚠ AI GENERATED" if label == "FAKE" else "✓ HUMAN ORIGIN"}** |
            """)

        st.markdown("</div>", unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="placeholder-box">
        <span style="font-size:4rem;opacity:0.3;
        filter:drop-shadow(0 0 10px rgba(0,255,136,0.5))">👁️</span>
        <div class="placeholder-text">Upload image to begin analysis</div>
    </div>""", unsafe_allow_html=True)

st.markdown(
    '<div class="footer">DeepScan · Powered by ResNet18 · PyTorch · 96% Accuracy</div>',
    unsafe_allow_html=True
)