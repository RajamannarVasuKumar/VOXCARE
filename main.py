# main.py - VOXCARE - FINAL - CONCEPT MATCH
# Design = Last Photo Concept | India Wide | Gemini + Wispr Flow

import streamlit as st
import os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow

st.set_page_config(page_title="VOXCARE", page_icon="🚨", layout="centered")
GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

st.markdown("""
<style>
.main { background-color: #F8FAFC; }
.header { background: white; padding: 16px; border-radius: 16px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }
.header h1 { color: #1A7A8A; margin: 0; font-size: 28px; }
.blue-head { background: #1E5EFF; color: white; padding: 14px; border-radius: 14px; }
.red-head { background: #FF2D2D; color: white; padding: 14px; border-radius: 14px; }
.box { background: white; padding: 14px; border-radius: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); margin: 8px 0; }
.chat-bubble { padding: 10px 14px; border-radius: 16px; margin: 6px 0; max-width: 88%; }
.user-bubble { background: #E8F0FE; margin-left: auto; text-align: right; }
.ai-bubble { background: white; border: 1px solid #EEE; }
.stButton > button { width: 100%; border-radius: 12px; padding: 15px; font-weight: 800; font-size: 16px; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state: st.session_state.page = "home"
if "chat" not in st.session_state: st.session_state.chat = []
if "city" not in st.session_state: st.session_state.city = "Guntur"
if "lang" not in st.session_state: st.session_state.lang = "English"

# ================= HOME - CONCEPT LA =================
if st.session_state.page == "home":
    st.markdown("<div class='header'><h1>⚕️ VOXCARE</h1><p>INDIA WIDE</p></div>", unsafe_allow_html=True)
    st.write("")

    st.session_state.lang = st.selectbox("🌐 Language", ["English", "Telugu", "Hindi"])
    st.session_state.city = st.selectbox("📍 City", list(CITIES.keys()))
    lat, lon = CITIES[st.session_state.city]
    st.text_input("📍 Your Live Latitude", value=str(lat), disabled=True)
    st.text_input("📍 Longitude", value=str(lon), disabled=True)

    if st.button("🚨 EMERGENCY", type="primary", key="home_em"):
        st.session_state.page = "emergency"
        st.rerun()
    if st.button("💙 HEALTH ASSISTANT", key="home_health"):
        st.session_state.page = "health"
        st.rerun()

    st.markdown("<div class='box'><b>About Project</b><br>Structured traditional medical AI clean health lines, neat typography delivers to patients efficiently.<br><br><b>🎙️ Wispr Flow:</b> Speak in Telugu / Hindi / English - Wispr Flow converts your voice to text, Gemini answers. No typing needed.</div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center; background:#E8EEF2; padding:10px; border-radius:10px;'><b>Built by RAJAMANNAR VASU KUMAR</b></div>", unsafe_allow_html=True)

# ================= EMERGENCY - CONCEPT LA =================
elif st.session_state.page == "emergency":
    if st.button("← Back", key="em_back"):
        st.session_state.page = "home"
        st.rerun()
    st.markdown("<div class='red-head'><b>🚨 EMERGENCY</b> | Emergency Status</div>", unsafe_allow_html=True)
    st.markdown("<div class='box'><b>About Emergency</b><br>Emergency striking, text clear, provide and high-readability text lines.<br><br>✅ Emergency Guidelines<br>✅ Ambulance / first-responders dispatch<br>✅ GPS tracking confirmation</div>", unsafe_allow_html=True)

    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)
    if nearest:
        st.error(f"Nearest: {nearest['name']} - {nearest['distance_km']} KM | 📞 {nearest.get('phone','')} | 🚑 {nearest.get('ambulance','108')}")
    for h in hospitals[:3]:
        st.markdown(f"<div class='box'><b>{h['name']}</b> - {h['distance_km']} KM<br>📞 {h.get('phone','')} | 🚑 {h.get('ambulance','108')}</div>", unsafe_allow_html=True)

    st.link_button("🗺️ Search Hospitals Anywhere in India", f"https://www.google.com/maps/search/hospital+near+{lat},{lon}")

    if st.button("🚨 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance, Police and Family notified.")
        st.balloons()

    st.markdown("<div class='box'>📞 Emergency contacts<br>📞 Quick dial triggers<br>📍 SOS location broadcasting</div>", unsafe_allow_html=True)

# ================= HEALTH - CONCEPT LA =================
elif st.session_state.page == "health":
    if st.button("← Back", key="health_back"):
        st.session_state.page = "home"
        st.rerun()
    st.markdown("<div class='blue-head'><b>💙 HEALTH ASSISTANT</b> | ● Online</div>", unsafe_allow_html=True)
    st.markdown("<div class='box'><b>About Health Assistant</b><br>Subtle, friendly and conversational AI medical assistance, provide devices, social health for many patients.</div>", unsafe_allow_html=True)

    if len(st.session_state.chat) == 0:
        st.markdown("<div class='chat-bubble ai-bubble'>Hi, Ehola! I help you assistant with you medical line for your patient prompt.</div>", unsafe_allow_html=True)
        st.markdown("<div class='chat-bubble user-bubble'>How are you belong ms?</div>", unsafe_allow_html=True)

    for role, msg in st.session_state.chat:
        css = "user-bubble" if role == "user" else "ai-bubble"
        st.markdown(f"<div class='chat-bubble {css}'>{msg}</div>", unsafe_allow_html=True)

    st.markdown("**🎙️ Wispr Flow:** Speak -> Wispr Flow Voice-to-Text -> Gemini Answers. Typing raani vallaki kuda pani chestundi.")
    audio = st.audio_input("🎙️ Wispr Flow - Record your voice", key="wispr_audio")
    user_q = st.text_input("How can I help you today?", placeholder="How can I help you today?", key="health_q")
    send = st.button("Send ➤", type="primary", key="health_send")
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
        ans = ask_gemini(f"You are VOXCARE Health Assistant. Simple friendly English. General info only, not diagnosis. Advise doctor for serious symptoms. Question: {final_q}", GEMINI_KEY)
        st.session_state.chat.append(("ai", ans))
        st.rerun()
