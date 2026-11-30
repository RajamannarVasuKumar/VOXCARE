# main.py - VOXCARE - FINAL
# By RAJAMANNAR VASU KUMAR - Mechanical
# For Computer Science - Emergency + Health Assistant

import streamlit as st
import os
from voxcare import CITIES, get_nearest_hospital, get_sorted_hospitals, ask_gemini, transcribe_with_wispr_flow

st.set_page_config(page_title="VOXCARE", page_icon="VOXCARE", layout="centered")

GEMINI_KEY = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not GEMINI_KEY:
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

st.markdown("""
<style>
header[data-testid="stHeader"] { display: none; }
div[data-testid="stToolbar"] { display: none; }
div[data-testid="stButton"] { width: 100% !important; display: block !important; }
button[data-testid="stBaseButton-primary"] { width: 100% !important; min-height: 70px !important; background: #FF2D2D !important; color: white !important; border: none !important; border-radius: 16px !important; font-size: 20px !important; font-weight: 800 !important; }
button[data-testid="stBaseButton-secondary"] { width: 100% !important; min-height: 70px !important; background: #1E5EFF !important; color: white !important; border: none !important; border-radius: 16px !important; font-size: 20px !important; font-weight: 800 !important; }
.header { background: white; padding: 16px; border-radius: 16px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }
.header h1 { color: #1A7A8A; margin: 0; font-size: 34px; }
.blue-head { background: #1E5EFF; color: white; padding: 16px; border-radius: 14px; text-align: center; font-size: 19px; font-weight: 800; }
.red-head { background: #FF2D2D; color: white; padding: 16px; border-radius: 14px; text-align: center; font-size: 19px; font-weight: 800; }
.box { background: white; padding: 14px; border-radius: 14px; box-shadow: 0 2px 8px rgba
