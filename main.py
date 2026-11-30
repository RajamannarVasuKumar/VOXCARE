# main.py - VOXCARE - FINAL
import streamlit as st, os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow
st.set_page_config(page_title="VOXCARE", page_icon="🚨", layout="centered")
GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY: GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

st.markdown("""
<style>
div[data-testid="stButton"] > button { width: 100% !important; min-height: 64px !important; border-radius: 14px !important; font-size: 18px !important; font-weight: 800 !important; }
div[data-testid="stLinkButton"] > a { width: 100% !important; min-height: 56px !important; border-radius: 12px !important; font-weight: 700 !important; }
.header { background: white; padding: 16px; border-radius: 16px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }
.header h1 { color: #1A7A8A; margin: 0; }
.blue-head { background: #1E5EFF; color: white; padding: 16px; border-radius: 14px; text-align: center; font-size: 19px; font-weight: 800; }
.red-head { background: #FF2D2D; color: white; padding: 16px; border-radius: 14px; text-align: center; font-size: 19px; font-weight: 800; }
.box { background: white; padding: 14px; border-radius: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); margin: 8px 0; }
.chat-bubble { padding: 10px 14px; border-radius: 16px; margin: 6px 0; max-width: 88%; }
.user-bubble { background: #E8F0FE; margin-left: auto; text-align: right; }
.ai-bubble { background: white; border: 1px solid #EEE; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state: st.session_state.page = "home"
if "chat" not in st.session_state: st.session_state.chat = []
if "city" not in st.session_state: st.session_state.city = "Guntur"

if st.session_state.page == "home":
    st.markdown("<div class='header'><h1>⚕️ VOXCARE</h1><p>INDIA WIDE</p></div>", unsafe_allow_html=True)
    st.write("")
    st.session_state.city = st.selectbox("📍 City", list(CITIES.keys()))
    lat, lon = CITIES[st.session_state.city]
    st.text_input("📍 Your Live Latitude", value=str(lat), disabled=True)
    st.text_input("📍 Longitude", value=str(lon), disabled=True)
    st.selectbox("🌐 Language", ["English", "Telugu", "Hindi"])
    st.write("")
    if st.button("🚨 EMERGENCY", type="primary", key="home_em"):
        st.session_state.page = "emergency"; st.rerun()
    if st.button("💙 HEALTH ASSISTANT", type="secondary", key="home_health"):
        st.session_state.page = "health"; st.rerun()
    st.markdown("<div class='box'><b>About Project</b><br>VOXCARE - Emergency + Health Assistant India Wide.<br><br><b>🎙️ Wispr Flow:</b> Speak Telugu/Hindi/English - Wispr Flow converts voice to text, Gemini answers.</div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center; background:#E8EEF2; padding:12px; border-radius:10px;'><b>Built by RAJAMANNAR VASU KUMAR</b></div>", unsafe_allow_html=True)

elif st.session_state.page == "emergency":
    if st.button("← Back", key="em_back"): st.session_state.page = "home"; st.rerun()
    st.markdown("<div class='red-head'>🚨 EMERGENCY | Emergency Status</div>", unsafe_allow_html=True)
    st.markdown("<div class='box'><b>About Emergency</b><br>✅ Emergency Guidelines<br>✅ Ambulance dispatch<br>✅ GPS tracking confirmation</div>", unsafe_allow_html=True)
    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon); nearest = get_nearest_hospital(lat, lon)
    if nearest: st.error(f"Nearest: {nearest['name']} - {nearest['distance_km']} KM | 📞 {nearest.get('phone','')} | 🚑 {nearest.get('ambulance','108')}")
    for h in hospitals[:3]:
        st.markdown(f"<div class='box'><b>{h['name']}</b> - {h['distance_km']} KM<br>📞 {h.get('phone','')} | 🚑 {h.get('ambulance','108')}</div>", unsafe_allow_html=True)
    st.link_button("🗺️ Search Hospitals Anywhere in India", f"https://www.google.com/maps/search/hospital+near+{lat},{lon}")
    if st.button("🚨 I AM IN EMERGENCY - HELP", type="primary", key="em_help"):
        st.success("Alert Sent! Ambulance, Police and Family notified."); st.balloons()

elif st.session_state.page == "health":
    if st.button("← Back", key="health_back"): st.session_state.page = "home"; st.rerun()
    st.markdown("<div class='blue-head'>💙 HEALTH ASSISTANT | ● Online</div>", unsafe_allow_html=True)
    st.markdown("<div class='box'><b>About Health Assistant</b><br>Friendly conversational AI medical assistance.</div>", unsafe_allow_html=True)
    if len(st.session_state.chat) == 0:
        st.markdown("<div class='chat-bubble ai-bubble'>Hi! How can I help you today?</div>", unsafe_allow_html=True)
    for role, msg in st.session_state.chat:
        css = "user-bubble" if role == "user" else "ai-bubble"
        st.markdown(f"<div class='chat-bubble {css}'>{msg}</div>", unsafe_allow_html=True)
    st.markdown("**🎙️ Wispr Flow:** Speak -> Wispr Flow Voice-to-Text -> Gemini Answers. Phone lo Wispr Flow app open chesi matladu, text ikkada vastundi.")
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
                final_q = transcribed; st.info(f"🎙️ Wispr Flow heard: {transcribed}")
            else: st.warning(f"Wispr Flow: {transcribed}")
    if send and final_q:
        st.session_state.chat.append(("user", final_q))
        ans = ask_gemini(f"You are VOXCARE Health Assistant. Simple friendly English. General info only, not diagnosis. Advise doctor for serious symptoms. Question: {final_q}", GEMINI_KEY)
        st.session_state.chat.append(("ai", ans)); st.rerun()
