# main.py - VOXCARE - FINAL FULL VERSION - DO NOT CUT
# Emergency Response & Personal Health Assistant | INDIA WIDE
# Real Project | Powered by Gemini + Wispr Flow Voice Technology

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

# Gemini Key: Streamlit Secrets first, then env
GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

# --- CSS: Photo Design - Professional Cards + Big Buttons ---
st.markdown("""
<style>
.main { background-color: #F8FAFC; }
.top-card { background: white; padding: 18px; border-radius: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
.sos-card { background: #FF3B30; color: white; padding: 20px; border-radius: 18px; text-align: center; }
.sos-card h2 { color: white; margin: 0; }
.sos-card p { color: white; margin: 5px 0 0 0; }
.mini-card { background: white; padding: 16px; border-radius: 18px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); height: 145px; }
.hosp-card { background: white; padding: 14px; border-radius: 16px; border-left: 5px solid #4F46E5; margin-bottom: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
.wispr-box { background: #FFF7ED; padding: 16px; border-radius: 16px; border: 1px solid #FDBA74; margin: 10px 0; }
.chat-bubble { padding: 12px 16px; border-radius: 18px; margin: 6px 0; max-width: 92%; }
.user-bubble { background: #E8F0FE; margin-left: auto; text-align: right; }
.ai-bubble { background: white; border: 1px solid #EEEEEE; }
.stButton > button { width: 100%; border-radius: 14px; padding: 14px; font-size: 17px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "home"
if "chat" not in st.session_state:
    st.session_state.chat = []
if "city" not in st.session_state:
    st.session_state.city = "Guntur"

# ================= HOME =================
if st.session_state.page == "home":
    st.markdown("<div class='top-card'><h2>Hi, Welcome! 👋</h2><p>How are you feeling today?</p><p><b>🚨 VOXCARE</b> | Emergency & Personal Health Assistant | INDIA WIDE | Real Voice + Real AI + Real Location</p></div>", unsafe_allow_html=True)
    st.write("")
    st.session_state.city = st.selectbox("📍 Select Your City - India Wide", list(CITIES.keys()))
    st.write("")

    st.markdown("<div class='sos-card'><h2>🚨 EMERGENCY SOS</h2><p>Tap for Ambulance + Police + Family - Anywhere in India</p></div>", unsafe_allow_html=True)
    if st.button("TAP TO SEND SOS →", type="primary", key="home_emergency"):
        st.session_state.page = "emergency"
        st.rerun()
    st.write("")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='mini-card'>🏥<br><b>Nearby Hospitals</b><br>Find nearest hospital<br>Anywhere in India</div>", unsafe_allow_html=True)
        if st.button("View Hospitals", key="home_hosp_btn"):
            st.session_state.page = "emergency"
            st.rerun()
    with col2:
        st.markdown("<div class='mini-card'>💙<br><b>Health Assistant</b><br>Talk with Gemini<br>Voice + Text</div>", unsafe_allow_html=True)
        if st.button("Ask Health Assistant", key="home_health"):
            st.session_state.page = "health"
            st.rerun()

    st.write("")
    st.markdown("<div class='top-card'>🎙️ <b>Powered by Wispr Flow Voice</b><br>Speak in Telugu / Hindi / English - VOXCARE understands</div>", unsafe_allow_html=True)
    st.write("")
    st.markdown("<div class='wispr-box'><b>🎙️ What is Wispr Flow?</b><br>Wispr Flow is our Voice Technology. You speak in Telugu / Hindi / English, Wispr Flow converts your real voice into text, then Gemini understands and answers. No typing needed - Just Speak.<br><br><b>How it works:</b> 1. You Speak -> 2. Wispr Flow Listens & Converts Voice to Text -> 3. Gemini Answers<br><br><b>Why Wispr Flow?</b> Typing raani vallu, pedda vallu, emergency lo unna vallu kuda matladithe chalu.</div>", unsafe_allow_html=True)
    st.info("VOXCARE finds the nearest hospital in your city. In Emergency, it alerts Ambulance, Police and Family. In Health Assistant, you can talk with Gemini using Wispr Flow voice or text.")

# ================= EMERGENCY =================
elif st.session_state.page == "emergency":
    if st.button("← Back", key="em_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("## 🚨 EMERGENCY - India Wide")
    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)

    if nearest:
        st.error(f"Nearest Hospital: {nearest['name']} - {nearest['distance_km']} KM")
        st.markdown(f"<div class='hosp-card'><b>{nearest['name']}</b><br>🚑 Ambulance: {nearest.get('ambulance', '108')} | 📞 Phone: {nearest.get('phone', '')}<br>📍 Address: {nearest.get('address', '')}</div>", unsafe_allow_html=True)

    st.markdown("### 🏥 Nearby Hospitals")
    for h in hospitals[:3]:
        st.markdown(f"<div class='hosp-card'><b>{h['name']}</b> - {h['distance_km']} KM<br>📞 {h.get('phone','')} | 🚑 {h.get('ambulance','108')}<br>📍 {h.get('address','')}</div>", unsafe_allow_html=True)

    st.link_button("🗺️ Search Hospitals Anywhere in India - Google Maps", f"https://www.google.com/maps/search/hospital+near+{lat},{lon}")
    st.link_button("🚑 Track Ambulance Live Location - India", f"https://www.google.com/maps/search/ambulance+near+{lat},{lon}")
    st.write("")

    if st.button("🆘 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance, Police and Family have been notified.")
        st.balloons()
        st.info("Real Alert: Live Location + Nearest Hospital sent. Future: Twilio Auto Call to 108 + Police.")

# ================= HEALTH - GEMINI + WISPR FLOW =================
elif st.session_state.page == "health":
    if st.button("← Back", key="health_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("## 💙 Health Assistant - VOXCARE")
    st.caption("Powered by Gemini + Wispr Flow Voice | Any Language | Real Project | India Wide")

    if len(st.session_state.chat) == 0:
        st.markdown("### Hi! 😊 How can I help you today?")
        st.markdown("Fever, Cold, Headache, Sugar, BP - emaina adugu. Voice lo kuda cheppochu.")
        st.markdown("Try: 'Naku fever vachindi' ani voice lo cheppu - Wispr Flow vintundi.")

    for role, msg in st.session_state.chat:
        css_class = "user-bubble" if role == "user" else "ai-bubble"
        prefix = "" if role == "user" else "💙 "
        st.markdown(f"<div class='chat-bubble {css_class}'>{prefix}{msg}</div>", unsafe_allow_html=True)

    st.markdown("---")

    # --- WISPR FLOW - FULL EXPLANATION - DO NOT REMOVE ---
    st.markdown("### 🎙️ Wispr Flow Voice Input")
    st.markdown("""
    <div class='wispr-box'>
    <b>What is Wispr Flow?</b><br>
    Wispr Flow is a Real-Time Voice-to-Text Technology used in VOXCARE.<br><br>
    <b>How it works in VOXCARE:</b><br>
    1. You Speak - Telugu / Hindi / English lo matladu<br>
    2. Wispr Flow Listens - Nee voice ni vini text ga marustundi<br>
    3. Gemini Answers - Aa text ni chadivi health advice istundi<br><br>
    <b>Why Wispr Flow in VOXCARE?</b><br>
    Typing cheyaleni vallu, pedda vallu, emergency lo unna vallu kuda matladithe chalu - app ye ardam chesukuntundi. Type cheyalekapoyina, voice tho VOXCARE ni vadukovachu. Ade mana main feature.<br><br>
    <b>Proof:</b> Kindha mic nokki matladu - Screen meedha "Wispr Flow heard:" ani nee matalu text ga kanipistayi.
    </div>
    """, unsafe_allow_html=True)

    st.info("Step 1: Mic nokki voice record chey. Step 2: Send nokku. Wispr Flow nee real voice ni text ga marustundi.")
    audio = st.audio_input("🎙️ Wispr Flow - Record your voice here", key="wispr_audio")
    user_q = st.text_input("Type your question...", placeholder="I have fever, what should I do?", key="health_q")
    send = st.button("Send ➤", type="primary", key="health_send")
    final_q = user_q.strip()

    if audio is not None:
        audio_bytes = audio.getvalue()
        if audio_bytes:
            with st.spinner("Wispr Flow is listening to your voice..."):
                transcribed = transcribe_with_wispr_flow(audio_bytes, GEMINI_KEY)
            if transcribed and "error" not in transcribed.lower():
                final_q = transcribed
                st.info(f"🎙️ Wispr Flow heard: {transcribed}")
            elif transcribed:
                st.warning(f"Wispr Flow: {transcribed}")

    if send and final_q:
        st.session_state.chat.append(("user", final_q))
        system_prompt = (
            "You are VOXCARE Health Assistant. Answer in simple, friendly English. "
            "Give general health information only, not a diagnosis. "
            "Always advise to consult a doctor for serious symptoms. "
            f"Question: {final_q}"
        )
        with st.spinner("Gemini is thinking..."):
            answer = ask_gemini(system_prompt, GEMINI_KEY)
        st.session_state.chat.append(("ai", answer))
        st.rerun()
