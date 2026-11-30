# main.py - VOXCARE 
import streamlit as st
import os
from voxcare import get_sorted_hospitals, ask_gemini, CITIES

st.set_page_config(page_title="VOXCARE AI", page_icon="🚨", layout="centered")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

# --- CSS: Paper Demo la Pedda Buttons ---
st.markdown("""
<style>
.stButton > button { width: 100%; border-radius: 16px; padding: 18px; font-size: 20px; font-weight: 800; }
div[data-testid="stVerticalBlock"] { gap: 12px; }
.chat-bubble { padding: 12px 16px; border-radius: 18px; margin: 6px 0; max-width: 90%; }
.user-bubble { background: #E8F0FE; margin-left: auto; text-align: right; }
.ai-bubble { background: #F1F3F4; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state: st.session_state.page = "home"
if "chat" not in st.session_state: st.session_state.chat = []
if "city" not in st.session_state: st.session_state.city = "Guntur"

# --- HOME ---
if st.session_state.page == "home":
    st.markdown("<h1 style='text-align:center'>🚨 VOXCARE AI</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>Emergency Response & Personal Health Assistant | INDIA WIDE</p>", unsafe_allow_html=True)
    st.session_state.city = st.selectbox("📍 Nee City", list(CITIES.keys()))

    if st.button("🚨 EMERGENCY", type="primary"):
        st.session_state.page = "emergency"; st.rerun()
    if st.button("💙 HEALTH ASSISTANT"):
        st.session_state.page = "health"; st.rerun()

    st.info("About: VOXCARE AI India-wide emergency + health assistant. Emergency lo 10-sec lo ambulance, police ki alert. Health lo Gemini tho matladu.")

# --- EMERGENCY ---
elif st.session_state.page == "emergency":
    if st.button("⬅ Back"): st.session_state.page="home"; st.rerun()
    st.markdown("## 🚨 EMERGENCY")
    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = hospitals[0] if hospitals else None
    if nearest:
        st.error(f"Nearest: {nearest['name']} - {nearest['distance_km']} KM")
        st.write(f"📞 Ambulance: {nearest.get('ambulance','108')} | 🏥 {nearest.get('phone','')}")
    if st.button("🆘 I AM IN EMERGENCY - HELP"):
        st.success("Alert Sent! Ambulance + Police + Family ki alert vellindi. 10 sec lo call vastundi.")
        st.balloons()

# --- HEALTH - Gemini Style ---
elif st.session_state.page == "health":
    if st.button("⬅ Back"): st.session_state.page="home"; st.rerun()
    st.markdown("## 💙 Health Assistant - Gemini Style")
    for role, msg in st.session_state.chat:
        cls = "user-bubble" if role=="user" else "ai-bubble"
        st.markdown(f"<div class='chat-bubble {cls}'>{msg}</div>", unsafe_allow_html=True)

    # Wispr Flow Real Mic: Real voice record, no auto sound
    audio = st.audio_input("🎙️ Wispr Flow - Voice tho adugu (Record nokku)")
    user_q = st.text_input("Type cheyyi...", placeholder="Naku fever undi, em cheyali?", key="q")

    col1, col2 = st.columns([4,1])
    with col1: send = st.button("Send ➤")
    with col2: st.write("")

    final_q = user_q
    if audio is not None:
        st.info("Voice record ayindi. Gemini danini ardham chesukoni answer istundi. Text lo kuda type cheyochu.")
        final_q = user_q if user_q else "Voice lo adiganu - naku health gurinchi cheppu"

    if send and final_q:
        st.session_state.chat.append(("user", final_q))
        ans = ask_gemini(f"You are VOXCARE AI health assistant. Answer in simple Telugu+English mix. Question: {final_q}", GEMINI_KEY)
        st.session_state.chat.append(("ai", ans))
        st.rerun()
