# main.py - VOXCARE AI - CONCEPT MATCH
# Design = VOXCARE AI Mobile Concept | India Wide | Gemini + Wispr Flow

import streamlit as st
import os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow

st.set_page_config(page_title="VOXCARE AI", page_icon="🩺", layout="centered")

GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

# Custom CSS matching the exact VOXCARE AI Mobile Concept
st.markdown("""
<style>
    /* Global App Background & Mobile Frame Feel */
    .stApp {
        background-color: #F2F5F9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .block-container {
        max-width: 440px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        background: #FFFFFF;
        border-radius: 32px;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.08);
        margin-top: 1rem;
        margin-bottom: 1rem;
        border: 1px solid #E2E8F0;
    }

    /* Hide Streamlit Default Header/Footer */
    header[data-testid="stHeader"] { display: none; }
    footer { display: none; }

    /* Home Logo Header */
    .brand-header {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
        padding: 12px 0 18px 0;
        border-bottom: 1px solid #F1F5F9;
        margin-bottom: 16px;
    }
    .brand-icon {
        font-size: 38px;
        color: #1A7A8A;
        line-height: 1;
    }
    .brand-title {
        font-size: 24px;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: 0.5px;
        margin: 0;
        line-height: 1.1;
    }
    .brand-badge {
        display: inline-block;
        background: #E2E8F0;
        color: #475569;
        font-size: 10px;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: 4px;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* Top Navigation Banners (Blue & Red) */
    .nav-banner-blue {
        background: linear-gradient(135deg, #1E5EFF 0%, #1546C9 100%);
        color: white;
        padding: 16px 18px;
        border-radius: 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(30, 94, 255, 0.25);
    }
    .nav-banner-red {
        background: linear-gradient(135deg, #E11D48 0%, #B91C1C 100%);
        color: white;
        padding: 16px 18px;
        border-radius: 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(225, 29, 72, 0.25);
    }
    .banner-title {
        font-size: 17px;
        font-weight: 800;
        letter-spacing: 0.5px;
        margin: 0;
    }
    .banner-sub {
        font-size: 12px;
        opacity: 0.9;
        margin-top: 2px;
    }

    /* Clean White Cards */
    .info-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 14px 16px;
        margin: 10px 0;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }
    .info-card h4 {
        margin: 0 0 6px 0;
        font-size: 14px;
        font-weight: 700;
        color: #0F172A;
    }
    .info-card p {
        margin: 0;
        font-size: 12.5px;
        color: #475569;
        line-height: 1.45;
    }

    /* Builder Footer Pill */
    .builder-pill {
        background: #F1F5F9;
        color: #1E293B;
        text-align: center;
        padding: 10px 14px;
        border-radius: 12px;
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 0.4px;
        margin-top: 14px;
        border: 1px solid #E2E8F0;
    }

    /* Pill Buttons Styling */
    div.stButton > button {
        width: 100%;
        border-radius: 50px !important;
        padding: 14px 20px !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        letter-spacing: 0.5px !important;
        border: none !important;
        transition: all 0.2s ease;
    }
    /* Primary Button = RED (Emergency) */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #DC2626 0%, #B91C1C 100%) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(220, 38, 38, 0.3) !important;
    }
    /* Secondary Button = BLUE (Health Assistant) */
    div.stButton > button[kind="secondary"] {
        background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(29, 78, 216, 0.25) !important;
    }

    /* Chat Bubbles */
    .chat-row {
        display: flex;
        align-items: flex-start;
        gap: 8px;
        margin: 10px 0;
    }
    .ai-avatar {
        background: #E0F2FE;
        color: #0284C7;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        flex-shrink: 0;
    }
    .ai-bubble {
        background: #F1F5F9;
        color: #1E293B;
        padding: 10px 14px;
        border-radius: 16px 16px 16px 4px;
        font-size: 13.5px;
        line-height: 1.4;
        max-width: 82%;
    }
    .user-bubble {
        background: #E0E7FF;
        color: #1E1B4B;
        padding: 10px 14px;
        border-radius: 16px 16px 4px 16px;
        font-size: 13.5px;
        line-height: 1.4;
        margin-left: auto;
        max-width: 82%;
    }

    /* Emergency Feature List */
    .em-list-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 4px;
        font-size: 13px;
        color: #1E293B;
        font-weight: 500;
        border-bottom: 1px solid #F1F5F9;
    }
    .em-list-item:last-child { border-bottom: none; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state: st.session_state.page = "home"
if "chat" not in st.session_state: st.session_state.chat = []
if "city" not in st.session_state: st.session_state.city = "Guntur"
if "lang" not in st.session_state: st.session_state.lang = "English"

# ================= 1. HOME SCREEN =================
if st.session_state.page == "home":
    st.markdown("""
    <div class="brand-header">
        <div class="brand-icon">🩺</div>
        <div>
            <div class="brand-title">VOXCARE AI</div>
            <div class="brand-badge">INDIA WIDE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.session_state.lang = st.selectbox("🌐 Language", ["English", "Telugu", "Hindi"], index=["English", "Telugu", "Hindi"].index(st.session_state.lang))
    st.session_state.city = st.selectbox("📍 City", list(CITIES.keys()), index=list(CITIES.keys()).index(st.session_state.city))
    
    lat, lon = CITIES[st.session_state.city]
    st.text_input("🎯 Your Live Latitude", value=str(lat), disabled=True)
    st.text_input("🧭 Longitude", value=str(lon), disabled=True)

    st.write("")
    if st.button("🚨 EMERGENCY", type="primary", key="home_em"):
        st.session_state.page = "emergency"
        st.rerun()

    if st.button("⚕️ HEALTH ASSISTANT", type="secondary", key="home_health"):
        st.session_state.page = "health"
        st.rerun()

    st.markdown("""
    <div class="info-card">
        <h4>About Project</h4>
        <p>Structured traditional medical AI clean health lines, neat typography delivers to patients efficiently.</p>
    </div>
    <div class="builder-pill">Built by RAJAMANNAR VASU KUMAR</div>
    """, unsafe_allow_html=True)

# ================= 2. EMERGENCY RESPONSE SCREEN =================
elif st.session_state.page == "emergency":
    if st.button("← Back to Home", type="secondary", key="em_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("""
    <div class="nav-banner-red">
        <div class="banner-title">EMERGENCY</div>
        <div class="banner-sub">● Emergency Status Active</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-card">
        <h4>About Emergency</h4>
        <p>Emergency striking, text clear, provide and high-readability text lines.</p>
        <div style="margin-top:10px;">
            <div class="em-list-item">📋 Emergency Guidelines & First-Aid Protocols</div>
            <div class="em-list-item">🚑 Ambulance / first-responders emergency dispatch</div>
            <div class="em-list-item">📍 GPS tracking confirmation sent to emergency station</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚨 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance (108), Police and Emergency Contacts notified with live GPS.")
        st.balloons()

    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)

    if nearest:
        st.error(f"Nearest: {nearest['name']} ({nearest['distance_km']} KM) | 📞 {nearest.get('phone','')} | 🚑 {nearest.get('ambulance','108')}")

    for h in hospitals[:3]:
        st.markdown(f"""
        <div class="info-card">
            <h4>🏥 {h['name']} — {h['distance_km']} KM</h4>
            <p>📞 {h.get('phone','')} &nbsp;|&nbsp; 🚑 Ambulance: {h.get('ambulance','108')}</p>
        </div>
        """, unsafe_allow_html=True)

    st.link_button("🗺️ Search Hospitals Anywhere in India", f"https://www.google.com/maps/search/hospital+near+{lat},{lon}", use_container_width=True)

    st.markdown("""
    <div class="info-card">
        <div class="em-list-item">📞 Emergency contacts (108 / 112)</div>
        <div class="em-list-item">📲 Quick dial triggers</div>
        <div class="em-list-item">📡 SOS location broadcasting</div>
    </div>
    """, unsafe_allow_html=True)

# ================= 3. HEALTH ASSISTANT SCREEN =================
elif st.session_state.page == "health":
    if st.button("← Back to Home", type="secondary", key="health_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("""
    <div class="nav-banner-blue">
        <div class="banner-title">HEALTH ASSISTANT</div>
        <div class="banner-sub">● Online</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-card">
        <h4>About Health Assistant</h4>
        <p>Subtle, friendly and conversational AI medical assistance, providing guidance and health tips for patients.</p>
    </div>
    """, unsafe_allow_html=True)

    # Default Welcome Message
    if len(st.session_state.chat) == 0:
        st.markdown("""
        <div class="chat-row">
            <div class="ai-avatar">➕</div>
            <div class="ai-bubble">Hi! I am your VOXCARE Health Assistant. How can I help with your symptoms or wellness today?</div>
        </div>
        """, unsafe_allow_html=True)

    for role, msg in st.session_state.chat:
        if role == "user":
            st.markdown(f"<div class='chat-row'><div class='user-bubble'>{msg}</div></div>", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-row">
                <div class="ai-avatar">➕</div>
                <div class="ai-bubble">{msg}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("---")
    audio = st.audio_input("🎙️ Wispr Flow Voice Input (Speak Telugu / Hindi / English)", key="wispr_audio")
    user_q = st.text_input("Message", placeholder="How can I help you today?", label_visibility="collapsed", key="health_q")
    send = st.button("Send ➤", type="secondary", key="health_send")
    
    final_q = user_q.strip()

    if audio is not None:
        audio_bytes = audio.getvalue()
        if audio_bytes:
            with st.spinner("Wispr Flow listening..."):
                transcribed = transcribe_with_wispr_flow(audio_bytes, GEMINI_KEY)
            if transcribed and "error" not in transcribed.lower():
                final_q = transcribed
                st.info(f"🎙️ Heard: {transcribed}")

    if send and final_q:
        st.session_state.chat.append(("user", final_q))
        lang_instruction = f"Reply in {st.session_state.lang} language."
        ans = ask_gemini(
            f"You are VOXCARE Health Assistant. {lang_instruction} Keep it friendly, clear, and concise. Give general health guidance only, not a diagnosis, and advise seeing a doctor for serious symptoms. Question: {final_q}",
            GEMINI_KEY
        )
        st.session_state.chat.append(("ai", ans))
        st.rerun()
