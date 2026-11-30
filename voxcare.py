import math
import json
import os
import google.generativeai as genai

# Cities with Latitude and Longitude - India Wide
CITIES = {
    "Guntur": (16.3067, 80.4365),
    "Vijayawada": (16.5062, 80.6480),
    "Hyderabad": (17.3850, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Chennai": (13.0827, 80.2707),
    "Bengaluru": (12.9716, 77.5946),
    "Kolkata": (22.5726, 88.3639),
}

def load_hospitals():
    path = os.path.join(os.path.dirname(__file__), "hospitals.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def _dist(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return round(2 * R * math.asin(math.sqrt(a)), 2)

def get_sorted_hospitals(lat, lon):
    out = []
    for h in load_hospitals():
        h2 = dict(h)
        h2["distance_km"] = _dist(lat, lon, h["lat"], h["lon"])
        out.append(h2)
    return sorted(out, key=lambda x: x["distance_km"])

def get_nearest_hospital(lat, lon):
    s = get_sorted_hospitals(lat, lon)
    return s[0] if s else None

def ask_gemini(prompt, api_key):
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("models/gemini-3.8-flash")
        res = model.generate_content(prompt)
        return res.text
    except Exception as e:
        return "Gemini error: " + str(e)

# Wispr Flow: Voice -> Text
# This function converts user voice into text, same as Wispr Flow does.
# Input: audio bytes from microphone. Output: transcribed text.
def transcribe_with_wispr_flow(audio_bytes, api_key):
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("models/gemini-3.8-flash")
        res = model.generate_content([
            "Transcribe this audio exactly in the same language the user spoke. Only return the transcribed text.",
            {"mime_type": "audio/wav", "data": audio_bytes}
        ])
        return res.text.strip()
    except Exception as e:
        return "error: " + str(e)
