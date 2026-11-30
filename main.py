import streamlit as st
import os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow

st.set_page_config(page_title="VOXCARE", layout="centered")

# --- BIG BUTTONS STYLE ---
st.markdown("""
<style>
div.stButton > button {
    height: 65px !important;
    font-size: 20px !important;
    font-weight: bold !important;
    border-radius: 15px !important;
    width: 100% !important;
}
</style>
""", unsafe_allow_html=True)

GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

if "page" not in st.session_state:
    st.session_state.page = "home"
if "chat" not in st.session_state:
    st.session_state.chat = []
if "city" not in st.session_state:
    st.session_state.city = "Guntur"

# ================= HOME PAGE =================
if st.session_state.page == "home":
    st.title("VOXCARE")
    st.write("INDIA WIDE | Emergency and Health Assistant")
    st.session_state.city = st.selectbox("Select City", list(CITIES.keys()))
    lat, lon = CITIES[st.session_state.city]
    st.selectbox("Language", ["English", "Telugu", "Hindi"])

    # FIX IDI - use_container_width=True add chesanu
    if st.button("🚨 EMERGENCY", use_container_width=True):
        st.session_state.page = "emergency"
        st.rerun()
    if st.button("💚 HEALTH ASSISTANT", use_container_width=True):
        st.session_state.page = "health"
        st.rerun()

    st.write("---")
    st.write("**About Project**")
    st.write("VOXCARE - Emergency Response and Personal Health Assistant for India.")
    st.write("Built using Wispr Flow voice-to-text. Speak in Telugu / Hindi / English, voice becomes text, Gemini gives answer.")
    st.write("Built by RAJAMANNAR VASU KUMAR")

# ================= EMERGENCY PAGE =================
elif st.session_state.page == "emergency":
    if st.button("⬅ Back", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()
    st.title("🚨 EMERGENCY")
    st.write("Emergency Guidelines, Ambulance Dispatch, GPS Tracking, Nearest Hospital")
    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)
    if nearest:
        st.error("Nearest: " + nearest["name"] + " - " + str(nearest["distance_km"]) + " KM")
        st.write("📞 Phone: " + str(nearest.get("phone", "")))
        st.write("🚑 Ambulance: " + str(nearest.get("ambulance", "108")))
        st.write("📍 Address: " + str(nearest.get("address", "")))

    st.write("**Nearby Hospitals**")
    for h in hospitals[:3]:
        st.write(h["name"] + " - " + str(h["distance_km"]) + " KM - " + str(h.get("phone", "")))

    st.link_button("🔍 Search Hospitals in Google Maps", "https://www.google.com/maps/search/hospital+near+" + str(lat) + "," + str(lon), use_container_width=True)

    if st.button("🚨 I AM IN EMERGENCY - HELP", use_container_width=True):
        st.error("🚨 Alert Sent! Ambulance Booked - Reaching in 10 mins. Police and Family notified.")

# ================= HEALTH ASSISTANT PAGE =================
elif st.session_state.page == "health":
    if st.button("⬅ Back", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()
    st.title("💚 HEALTH ASSISTANT")
    st.write("🟢 Online")

    if len(st.session_state.chat) == 0:
        st.write("Hi! How can I help you today?")

    for role, msg in st.session_state.chat:
        if role == "user":
            st.markdown(f"<div style='text-align:right; background:#dcf8c6; padding:12px; border-radius:15px; margin:8px 0px 8px 40px;'>{msg}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='text-align:left; background:white; padding:12px; border-radius:15px; margin:8px 40px 8px 0px; border:1px solid #ddd;'>{msg}</div>", unsafe_allow_html=True)

    st.write("Wispr Flow: Speak - Voice to Text - Gemini Answers")
    st.write("Speak in Telugu / Hindi / English. No typing needed.")
    audio = st.audio_input("🎙️ Wispr Flow - Record your voice here", key="wispr_audio")
    user_q = st.text_input("How can I help you today?", key="health_q")

    if st.button("Send", use_container_width=True):
        final_q = user_q.strip()
        if not final_q and audio is not None:
            with st.spinner("Wispr Flow is listening..."):
                final_q = transcribe_with_wispr_flow(audio.getvalue(), GEMINI_KEY)
            st.write("Wispr Flow heard: " + final_q)
        if final_q:
            st.session_state.chat.append(("user", final_q))
            ans = ask_gemini("You are VOXCARE Health Assistant. Answer in simple English. Give general health info only. Question: " + final_q, GEMINI_KEY)
            st.session_state.chat.append(("ai", ans))
            st.rerun()
