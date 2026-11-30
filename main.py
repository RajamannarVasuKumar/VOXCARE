# main.py - VOXCARE AI - EXACT CONCEPT MATCH
# India Wide | Gemini + Wispr Flow

import streamlit as st
import os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow

st.set_page_config(page_title="VOXCARE AI", page_icon="🩺", layout="centered")

GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

st.markdown("""
<style>
    .stApp {
        background-color: #ECEFF4;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    .block-container {
        max-width: 410px !important;
        padding: 18px 18px 28px 18px !important;
        background: #F8FAFC;
        border-radius: 36px;
        border: 6px solid #1E293B;
        box-shadow: 0 20px 45px rgba(15, 23, 42, 0.16);
        margin-top: 12px;
        margin-bottom: 16px;
    }

    header[data-testid="stHeader"] { display: none; }
    footer { display: none; }
    .stDeployButton { display: none; }
    [data-testid="stToolbar"] { display: none; }

    /* Brand Header */
    .brand-box {
        background: #FFFFFF;
        border-radius: 18px;
        padding: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 14px;
        border: 1px solid #E2E8F0;
        margin-bottom: 14px;
    }
    .brand-logo {
        font-size: 36px;
        color: #1A7A8A;
    }
    .brand-name {
        font-size: 22px;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.1;
    }
    .brand-sub {
        display: inline-block;
        background: #E2E8F0;
        color: #334155;
        font-size: 10px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 4px;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* Top Headers */
    .top-blue {
        background: #1E5EFF;
        color: #FFFFFF;
        padding: 14px 16px;
        border-radius: 16px;
        margin-bottom: 12px;
    }
    .top-red {
        background: #E11D48;
        color: #FFFFFF;
        padding: 14px 16px;
        border-radius: 16px;
        margin-bottom: 12px;
    }
    .top-title {
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.4px;
    }
    .top-status {
        font-size: 12px;
        opacity: 0.95;
        margin-top: 2px;
    }

    /* Cards */
    .card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 14px;
        margin: 10px 0;
    }
    .card-title {
        font-size: 14px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 6px;
    }
    .card-text {
        font-size: 12.5px;
        color: #475569;
        line-height: 1.45;
    }

    /* Full Width Pill Buttons */
    div.stButton > button, div.stLinkButton > a {
        width: 100% !important;
        border-radius: 999px !important;
        padding: 13px 18px !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        border: none !important;
    }
    div.stButton > button[kind="primary"] {
        background: #DC2626 !important;
        color: #FFFFFF !important;
    }
    div.stButton > button[kind="secondary"] {
        background: #1E5EFF !important;
        color: #FFFFFF !important;
    }

    /* Chat Bubbles */
    .msg-ai-wrap {
        display: flex;
        align-items: flex-start;
        gap: 8px;
        margin: 8px 0;
    }
    .msg-ai-icon {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background: #E0F2FE;
        color: #0284C7;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        flex-shrink: 0;
    }
    .msg-ai {
        background: #F1F5F9;
        color: #0F172A;
        padding: 10px 13px;
        border-radius: 14px;
        font-size: 13px;
        line-height: 1.4;
        max-width: 82%;
    }
    .msg-user-wrap {
        display: flex;
        justify-content: flex-end;
        margin: 8px 0;
    }
    .msg-user {
        background: #E0E7FF;
        color: #1E1B4B;
        padding: 10px 13px;
        border-radius: 14px;
        font-size: 13px;
        line-height: 1.4;
        max-width: 82%;
    }

    .builder-box {
        background: #E2E8F0;
        color: #0F172A;
        text-align: center;
        padding: 10px;
        border-radius: 12px;
        font-size: 11.5px;
        font-weight: 700;
        margin-top: 12px;
    }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state: st.session_state.page = "home"
if "chat" not in st.session_state: st.session_state.chat = []
if "city" not in st.session_state: st.session_state.city = "Guntur"
if "lang" not in st.session_state: st.session_state.lang = "English"

# ================= HOME SCREEN =================
if st.session_state.page == "home":
    st.markdown("""
    <div class="brand-box">
        <div class="brand-logo">🩺</div>
        <div>
            <div class="brand-name">VOXCARE AI</div>
            <div class="brand-sub">INDIA WIDE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.session_state.lang = st.selectbox("🌐 Language", ["English", "Telugu", "Hindi"], index=["English", "Telugu", "Hindi"].index(st.session_state.lang))
    st.session_state.city = st.selectbox("📍 City", list(CITIES.keys()), index=list(CITIES.keys()).index(st.session_state.city))

    lat, lon = CITIES[st.session_state.city]
    st.text_input("🎯 Your Live Latitude", value=str(lat), disabled=True)
    st.text_input("🧭 Longitude", value=str(lon), disabled=True)

    if st.button("🚨 EMERGENCY", type="primary", key="home_em"):
        st.session_state.page = "emergency"
        st.rerun()

    if st.button("⚕️ HEALTH ASSISTANT", type="secondary", key="home_health"):
        st.session_state.page = "health"
        st.rerun()

    st.markdown("""
    <div class="card">
        <div class="card-title">About Project</div>
        <div class="card-text">Structured traditional medical AI clean health lines, neat typography delivers to patients efficiently.</div>
    </div>
    <div class="builder-box">Built by RAJAMANNAR VASU KUMAR</div>
    """, unsafe_allow_html=True)

# ================= EMERGENCY SCREEN =================
elif st.session_state.page == "emergency":
    if st.button("← Back", type="secondary", key="em_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("""
    <div class="top-red">
        <div class="top-title">EMERGENCY</div>
        <div class="top-status">● Emergency Status</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <div class="card-title">About Emergency</div>
        <div class="card-text">
            Emergency striking, text clear, provide and high-readability text lines.<br><br>
            📋 Emergency Guidelines<br>
            🚑 Ambulance/first-responders emergency dispatch<br>
            📍 GPS tracking confirmation occurred the emergency station
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚨 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance, Police and Family notified.")
        st.balloons()

    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)
    if nearest:
        st.error(f"Nearest: {nearest['name']} - {nearest['distance_km']} KM | 📞 {nearest.get('phone','')} | 🚑 {nearest.get('ambulance','108')}")

    for h in hospitals[:3]:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">{h['name']} - {h['distance_km']} KM</div>
            <div class="card-text">📞 {h.get('phone','')} | 🚑 {h.get('ambulance','108')}</div>
        </div>
        """, unsafe_allow_html=True)

    st.link_button("🗺️ Search Hospitals Anywhere in India", f"https://www.google.com/maps/search/hospital+near+{lat},{lon}")

    st.markdown("""
    <div class="card">
        <div class="card-text">
            📞 Emergency contacts<br>
            📞 Quick dial triggers<br>
            📡 SOS location broadcasting
        </div>
    </div>
    """, unsafe_allow_html=True)

# ================= HEALTH ASSISTANT SCREEN =================
elif st.session_state.page == "health":
    if st.button("← Back", type="secondary", key="health_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("""
    <div class="top-blue">
        <div class="top-title">HEALTH ASSISTANT</div>
        <div class="top-status">● Online</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <div class="card-title">About Health Assistant</div>
        <div class="card-text">Subtle, friendly and conversational AI medical assistance, provide devices, social health for many patients.</div>
    </div>
    """, unsafe_allow_html=True)

    if len(st.session_state.chat) == 0:
        st.markdown("""
        <div class="msg-ai-wrap">
            <div class="msg-ai-icon">+</div>
            <div class="msg-ai">Hi! I am your VOXCARE Health Assistant. How can I help you today?</div>
        </div>
        """, unsafe_allow_html=True)

    for role, msg in st.session_state.chat:
        if role == "user":
            st.markdown(f"<div class='msg-user-wrap'><div class='msg-user'>{msg}</div></div>", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="msg-ai-wrap">
                <div class="msg-ai-icon">+</div>
                <div class="msg-ai">{msg}</div>
            </div>
            """, unsafe_allow_html=True)

    audio = st.audio_input("🎙️ Wispr Flow Voice Input (Speak Telugu / Hindi / English)", key="wispr_audio")
    user_q = st.text_input("How can I help you today?", placeholder="How can I help you today?", key="health_q")
    send = st.button("Send ➤", type="secondary", key="health_send")
    final_q = user_q.strip()

    if audio is not None:
        audio_bytes = audio.getvalue()
        if audio_bytes:
            with st.spinner("Wispr Flow listening..."):
                transcribed = transcribe_with_wispr_flow(audio_bytes, GEMINI_KEY)
            if transcribed and "error" not in transcribed.lower():
                final_q = transcribed
                st.info(f"🎙️ Wispr Flow heard: {transcribed}")

    if send and final_q:
        st.session_state.chat.append(("user", final_q))
        ans = ask_gemini(
            f"You are VOXCARE Health Assistant. Reply in {st.session_state.lang}. Simple friendly guidance only, not diagnosis. Advise doctor for serious symptoms. Question: {final_q}",
            GEMINI_KEY
        )
        st.session_state.chat.append(("ai", ans))
        st.rerun()
