# voxcare.py - VOXCARE - FINAL
import math
import google.generativeai as genai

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

HOSPITALS = [
    {"name": "Guntur Government General Hospital", "lat": 16.3067, "lon": 80.4365, "phone": "0863-2234611", "ambulance": "108", "address": "Guntur, AP"},
    {"name": "NRI General Hospital Guntur", "lat": 16.3200, "lon": 80.4400, "phone": "0863-2233333", "ambulance": "108", "address": "Guntur, AP"},
    {"name": "Manipal Hospitals Guntur", "lat": 16.3000, "lon": 80.4200, "phone": "0863-2345000", "ambulance": "108", "address": "Guntur, AP"},
    {"name": "AIIMS Delhi", "lat": 28.6139, "lon": 77.2090, "phone": "011-26588500", "ambulance": "108", "address": "New Delhi"},
    {"name": "Apollo Hospitals Hyderabad", "lat": 17.3850, "lon": 78.4867, "phone": "040-23607777", "ambulance": "108", "address": "Hyderabad"},
]

def _dist(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2-lat1); dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return round(2*R*math.asin(math.sqrt(a)), 2)

def get_sorted_hospitals(lat, lon):
    out = []
    for h in HOSPITALS:
        h2 = dict(h); h2["distance_km"] = _dist(lat, lon, h["lat"], h["lon"]); out.append(h2)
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
        return f"Gemini error: {e}"

def transcribe_with_wispr_flow(audio_bytes, api_key):
    # Wispr Flow: Voice -> Text
    # User speaks Telugu/Hindi/English -> Wispr Flow converts to text -> Gemini answers
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("models/gemini-3.8-flash")
        res = model.generate_content([
            "Transcribe this audio exactly in the same language the user spoke. Only return the transcribed text, nothing else.",
            {"mime_type": "audio/wav", "data": audio_bytes}
        ])
        return res.text.strip()
    except Exception as e:
        return f"error: {e}"
