# voxcare.py - VOXCARE Backend - India Wide
# Emergency + Health Assistant | Powered by Gemini + Wispr Flow

import json
import math
from google import genai

# Supported cities with lat/lon
CITIES = {
    "Guntur": (16.3067, 80.4365),
    "Hyderabad": (17.3850, 78.4867),
    "Vijayawada": (16.5062, 80.6480),
    "Vizag": (17.6868, 83.2185),
    "Chennai": (13.0827, 80.2707),
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.7041, 77.1025),
    "Kolkata": (22.5726, 88.3639),
}

def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return distance in KM between two coordinates."""
    radius = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(a))

def load_hospitals() -> list:
    """Load hospitals from hospitals.json. Return empty list if missing."""
    try:
        with open("hospitals.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def get_sorted_hospitals(lat: float, lon: float) -> list:
    """Return hospitals sorted by nearest distance."""
    hospitals = load_hospitals()
    for hospital in hospitals:
        try:
            hospital["distance_km"] = round(
                haversine(lat, lon, float(hospital["lat"]), float(hospital["lon"])), 2
            )
        except (KeyError, ValueError, TypeError):
            hospital["distance_km"] = 9999
    return sorted(hospitals, key=lambda x: x.get("distance_km", 9999))

def get_nearest_hospital(lat: float, lon: float):
    """Return nearest hospital or None."""
    hospitals = get_sorted_hospitals(lat, lon)
    return hospitals[0] if hospitals else None

def ask_gemini(prompt: str, api_key: str) -> str:
    """Ask Gemini for health assistant answer."""
    if not api_key:
        return "Gemini API Key is missing. Please set GEMINI_API_KEY in Streamlit Secrets."
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text.strip() if response.text else "No response from Gemini."
    except Exception as e:
        return f"Gemini error: {e}"

def transcribe_with_wispr_flow(audio_bytes: bytes, api_key: str) -> str:
    """
    Wispr Flow - Real Voice to Text.
    Converts recorded voice bytes to text using Gemini audio understanding.
    No auto-play, no fake sound. Called only when user records voice.
    """
    if not audio_bytes:
        return ""
    if not api_key:
        return "Voice received, but Gemini API Key is missing."
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                "Transcribe this audio exactly as spoken. Do not add extra text.",
                {"mime_type": "audio/wav", "data": audio_bytes},
            ],
        )
        return response.text.strip() if response.text else ""
    except Exception as e:
        return f"Wispr Flow error: {e}"
