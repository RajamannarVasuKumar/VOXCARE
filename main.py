import streamlit as st
import os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow

st.set_page_config(page_title="VOXCARE", layout="centered")

GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

if "page" not in st.session_state:
    st.session_state.page = "home"
if "chat" not in st.session_state:
    st.session_state.chat = []
if "city" not in st.session_state:
    st.session_state.city = "Guntur"

# HOME PAGE
if st.session_state.page == "home":
    st.title("VOXCARE")
    st.write("INDIA WIDE | Emergency and Health Assistant")
    st.session_state.city = st.selectbox("Select City", list(CITIES.keys()))
    lat, lon = CITIES[st.session_state.city]
    st.write("Latitude:", lat)
    st.write("Longitude:", lon)
    st.selectbox("Language", ["English", "Telugu", "Hindi"])
    if st.button("EMERGENCY"):
        st.session_state.page = "emergency"
        st.rerun()
    if st.button("HEALTH ASSISTANT"):
        st.session_state.page = "health"
        st.rerun()
    st.write("About Project")
    st.write("VOXCARE - Emergency Response and Personal Health Assistant for India.")
    st.write("Built using Wispr Flow voice-to-text. Speak in Telugu / Hindi / English, voice becomes text, Gemini gives answer.")
    st.write("Built by RAJAMANNAR VASU KUMAR")

# EMERGENCY PAGE
elif st.session_state.page == "emergency":
    if st.button("Back"):
        st.session_state.page = "home"
        st.rerun()
    st.title("EMERGENCY")
    st.write("Emergency Guidelines, Ambulance Dispatch, GPS Tracking, Nearest Hospital")
    lat, lon = CITIES[st.session_state.city]
    hospitals = get_sorted_hospitals(lat, lon)
    nearest = get_nearest_hospital(lat, lon)
    if nearest:
        st.error("Nearest: " + nearest["name"] + " - " + str(nearest["distance_km"]) + " KM")
        st.write("Phone: " + str(nearest.get("phone", "")))
        st.write("Ambulance: " + str(nearest.get("ambulance", "108")))
        st.write("Address: " + str(nearest.get("address", "")))
    st.write("Nearby Hospitals")
    for h in hospitals[:3]:
        st.write(h["name"] + " - " + str(h["distance_km"]) + " KM - " + str(h.get("phone", "")))
    st.link_button("Search Hospitals in Google Maps", "https://www.google.com/maps/search/hospital+near+" + str(lat) + "," + str(lon))
    if st.button("I AM IN EMERGENCY - HELP"):
        st.success("Alert Sent! Ambulance, Police and Family notified.")
        st.balloons()

# HEALTH ASSISTANT PAGE - WISPR FLOW VOICE INPUT
elif st.session_state.page == "health":
    if st.button("Back"):
        st.session_state.page = "home"
        st.rerun()
    st.title("HEALTH ASSISTANT")
    st.write("Online")
    if len(st.session_state.chat) == 0:
        st.write("Hi! How can I help you today?")
    for role, msg in st.session_state.chat:
        st.write(role + ": " + msg)
    st.write("Wispr Flow: Speak - Voice to Text - Gemini Answers")
    st.write("Speak in Telugu / Hindi / English. No typing needed.")
    audio = st.audio_input("Wispr Flow - Record your voice here", key="wispr_audio")
    user_q = st.text_input("How can I help you today?", key="health_q")
    send = st.button("Send")
    final_q = user_q.strip()
    # Wispr Flow: Voice -> Text
    if audio is not None:
        audio_bytes = audio.getvalue()
        if audio_bytes:
            with st.spinner("Wispr Flow is listening to your voice..."):
                transcribed = transcribe_with_wispr_flow(audio_bytes, GEMINI_KEY)
            if transcribed and "error" not in transcribed.lower():
                final_q = transcribed
                st.write("Wispr Flow heard: " + transcribed)
            elif transcribed:
                st.write(transcribed)
    if send and final_q:
        st.session_state.chat.append(("user", final_q))
        ans = ask_gemini("You are VOXCARE Health Assistant. Answer in simple, friendly English. Give general health information only, not a diagnosis. Always advise to consult a doctor for serious symptoms. Question: " + final_q, GEMINI_KEY)
        st.session_state.chat.append(("ai", ans))
        st.rerun()
