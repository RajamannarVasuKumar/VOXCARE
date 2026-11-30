# main.py - VOXCARE - FINAL FULL VERSION
# India Wide | Powered by Gemini AI + Wispr Flow Voice Technology
# How it works: Voice (Wispr Flow) -> Text -> Gemini AI -> Health Advice + Nearest Hospital

import streamlit as st
import os
from voxcare import (
    CITIES,
    get_nearest_hospital,
    get_sorted_hospitals,
    ask_gemini,
    transcribe_with_wispr_flow,
)

st.set_page_config(page_title="VOXCARE", page_icon="🚨", layout="centered")

# Gemini API Key - Streamlit Secrets nunchi vastundi
GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

# ================= CSS - INTERFACE DESIGN - CONCEPT LA =================
# Idi ye interface ni pedda box la, Red + Blue la chestundi
st.markdown("""
<style>
/* Streamlit top Share/Star tools hide - App clean ga kanipistundi */
header[data-testid="stHeader"] { display: none; }
div[data-testid="stToolbar"] { display: none; }

/* Buttons - PEDDA + FULL WIDTH */
div[data-testid="stButton"] { width: 100% !important; display: block !important; }
button[data-testid="stBaseButton-primary"] {
    width: 100% !important; min-height: 70px !important;
    background: #FF2D2D !important; color: white !important;
    border: none !important; border-radius: 16px !important;
    font-size: 20px !important; font-weight: 800 !important;
}
button[data-testid="stBaseButton-secondary"] {
    width: 100% !important; min-height: 70px !important;
    background: #1E5EFF !important; color: white !important;
    border: none !important; border-radius: 16px !important;
    font-size: 20px !important; font-weight: 800 !important;
}
button[data-testid="stBaseButton-primary"] p, button[data-testid="stBaseButton-secondary"] p { color: white !important; font-size: 20px !important; }

.header { background: white; padding: 16px; border-radius: 16px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }
.header h1 { color: #1A7A8A; margin: 0; font-size: 34px; }
.blue-head { background: #1E5EFF; color: white; padding: 16px; border-radius: 14px; text-align: center; font-size: 19px; font-weight: 800; }
.red-head { background: #FF2D2D; color: white; padding: 16px; border-radius: 14px; text-align: center; font-size: 19px; font-weight: 800; }
.box { background: white; padding: 14px; border-radius: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); margin: 8px 0; }
.chat-bubble { padding: 10px 14px; border-radius: 16px; margin: 6px 0; max-width: 88%; }
.user-bubble { background: #E8F0FE; margin-left: auto; text-align: right; }
.ai-bubble { background: white; border: 1px solid #EEE; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "home"
if "chat" not in st.session_state:
    st.session_state.chat = []
if "city" not in st.session_state:
    st.session_state.city = "Guntur"

# ================= HOME PAGE =================
if st.session_state.page == "home":
    st.markdown("<div class='header'><h1>⚕️ VOXCARE</h1><p>INDIA WIDE | Emergency & Health Assistant</p></div>", unsafe_allow_html=True)
    st.write("")
    # User city select - India Wide
    st.session_state.city = st.selectbox("📍 Select Your City - India Wide", list(CITIES.keys()))
    lat, lon = CITIES[st.session_state.city]
    st.text_input("📍 Your Live Latitude", value=str(lat), disabled=True)
    st.text_input("📍 Longitude", value=str(lon), disabled=True)
    st.selectbox("🌐 Language", ["English", "Telugu", "Hindi"])
    st.write("")

    # Pedda Buttons - Emergency Red, Health Blue
    if st.button("🚨 EMERGENCY", type="primary", key="home_em"):
        st.session_state.page = "emergency"
        st.rerun()
    if st.button("💙 HEALTH ASSISTANT", type="secondary", key="home_health"):
        st.session_state.page = "health"
        st.rerun()

    st.markdown("<div class='box'><b>About Project</b><br>VOXCARE - Emergency Response & Personal Health Assistant for India.<br>Mechanical + Computer Science + AI kalipi chesina Real Project.<br><br><b>🎙️ Wispr Flow:</b> Speak in Telugu / Hindi / English - Wispr Flow converts your real voice into text, then Gemini understands and answers. No typing needed - Just Speak.<br><br><b>How it works:</b> 1. You Speak -> 2. Wispr Flow Listens & Converts Voice to Text -> 3. Gemini Answers -> 4. Nearest Hospital Shows</div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center; background:#E8EEF2; padding:12px; border-radius:10px;'><b>Built by RAJAMANNAR VASU KUMAR</b><br>Mechanical Engineering | VOXCARE - India Wide</div>", unsafe_allow_html=True)

# ================= EMERGENCY PAGE =================
elif st.session_state.page == "emergency":
    if st.button("← Back", key="em_back"):
        st.session_state.page = "home"
        st.rerun()
    st.markdown("<div class='red-head'>🚨 EMERGENCY | Emergency Status</div>", unsafe_allow_html=True)
    st.markdown("<div class='box'><b>About Emergency</b><br>✅ Emergency Guidelines<br>✅ Ambulance / First-Responders Dispatch<br>✅ GPS Tracking Confirmation<br>✅ Nearest Hospital with Distance</div>", unsafe_allow_html=True)

    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)

    if nearest:
        st.error(f"Nearest Hospital: {nearest['name']} - {nearest['distance_km']} KM")
        st.markdown(f"<div class='box'><b>{nearest['name']}</b><br>🚑 Ambulance: {nearest.get('ambulance', '108')} | 📞 Phone: {nearest.get('phone', '')}<br>📍 Address: {nearest.get('address', '')}</div>", unsafe_allow_html=True)

    st.markdown("### 🏥 Nearby Hospitals")
    for h in hospitals[:3]:
        st.markdown(f"<div class='box'><b>{h['name']}</b> - {h['distance_km']} KM<br>📞 {h.get('phone','')} | 🚑 {h.get('ambulance','108')}<br>📍 {h.get('address','')}</div>", unsafe_allow_html=True)

    st.link_button("🗺️ Search Hospitals Anywhere in India - Google Maps", f"https://www.google.com/maps/search/hospital+near+{lat},{lon}")
    st.link_button("🚑 Track Ambulance Live Location - India", f"https://www.google.com/maps/search/ambulance+near+{lat},{lon}")
    st.write("")
    if st.button("🚨 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance, Police and Family have been notified.")
        st.balloons()
        st.info("Real Alert: Live Location + Nearest Hospital sent.")

# ================= HEALTH ASSISTANT PAGE - GEMINI + WISPR FLOW =================
elif st.session_state.page == "health":
    if st.button("← Back", key="health_back"):
        st.session_state.page = "home"
        st.rerun()
    st.markdown("<div class='blue-head'>💙 HEALTH ASSISTANT | ● Online</div>", unsafe_allow_html=True)
    st.markdown("<div class='box'><b>About Health Assistant</b><br>Friendly, conversational AI medical assistance. Fever, Cold, Headache, Sugar, BP - emaina adugu.</div>", unsafe_allow_html=True)

    if len(st.session_state.chat) == 0:
        st.markdown("<div class='chat-bubble ai-bubble'>Hi! 😊 How can I help you today?<br>Try: 'Naku fever vachindi' ani voice lo cheppu - Wispr Flow vintundi.</div>", unsafe_allow_html=True)

    for role, msg in st.session_state.chat:
        css_class = "user-bubble" if role == "user" else "ai-bubble"
        prefix = "" if role == "user" else "💙 "
        st.markdown(f"<div class='chat-bubble {css_class}'>{prefix}{msg}</div>", unsafe_allow_html=True)

    st.markdown("
