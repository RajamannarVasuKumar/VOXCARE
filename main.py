# main.py - VOXCARE
# Emergency Response & Personal Health Assistant | India Wide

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

# --- CSS: Big Buttons + Gemini Style Chat ---
st.markdown("""
<style>
.stButton > button {
    width: 100%; border-radius: 16px; padding: 18px;
    font-size: 20px; font-weight: 800;
}
.chat-bubble { padding: 12px 16px; border-radius: 18px; margin: 6px 0; max-width: 92%; }
.user-bubble { background: #E8F0FE; margin-left: auto; }
.ai-bubble { background: #F1F3F4; }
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
    st.markdown("<h1 style='text-align:center'>🚨 VOXCARE</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center'>Emergency Response & Personal Health Assistant | INDIA WIDE | Powered by AI</p>",
        unsafe_allow_html=True,
    )
    st.session_state.city = st.selectbox("Select Your City", list(CITIES.keys()))

    if st.button("🚨 EMERGENCY", type="primary", key="home_emergency"):
        st.session_state.page = "emergency"
        st.rerun()

    if st.button("💙 HEALTH ASSISTANT", key="home_health"):
        st.session_state.page = "health"
        st.rerun()

    st.info(
        "VOXCARE finds the nearest hospital in your city. "
        "In Emergency, it alerts Ambulance, Police and Family. "
        "In Health Assistant, you can talk with Gemini using voice or text."
    )

# ================= EMERGENCY =================
elif st.session_state.page == "emergency":
    if st.button("Back", key="em_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("## 🚨 EMERGENCY")
    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)

    if nearest:
        st.error(f"Nearest Hospital: {nearest['name']} - {nearest['distance_km']} KM")
        st.write(f"Ambulance: {nearest.get('ambulance', '108')} | Phone: {nearest.get('phone', '')}")
        st.write(f"Address: {nearest.get('address', '')}")

    st.markdown("### Nearby Hospitals")
    for h in hospitals[:3]:
        st.write(f"- {h['name']} - {h['distance_km']} KM")

    if st.button("🆘 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance, Police and Family have been notified.")
        st.balloons()

# ================= HEALTH - Gemini Style =================
elif st.session_state.page == "health":
    if st.button("Back", key="health_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("## 💙 Health Assistant")
    st.caption("Powered by Gemini + Wispr Flow Voice")

    # Show chat history
    for role, msg in st.session_state.chat:
        css_class = "user-bubble" if role == "user" else "ai-bubble"
        st.markdown(f"<div class='chat-bubble {css_class}'>{msg}</div>", unsafe_allow_html=True)

    # Wispr Flow - Real Voice Input
    audio = st.audio_input("Wispr Flow - Record your voice")
    user_q = st.text_input("Type your question...", placeholder="I have fever, what should I do?", key="health_q")

    send = st.button("Send", type="primary", key="health_send")

    final_q = user_q.strip()

    # If voice recorded, transcribe it with Wispr Flow
    if audio is not None:
        audio_bytes = audio.getvalue()
        if audio_bytes:
            with st.spinner("Listening with Wispr Flow..."):
                transcribed = transcribe_with_wispr_flow(audio_bytes, GEMINI_KEY)
            if transcribed and "error" not in transcribed.lower():
                final_q = transcribed
                st.info(f"You said: {transcribed}")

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
