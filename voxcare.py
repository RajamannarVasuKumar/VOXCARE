import math
import json
import os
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

OFFLINE = {
    "fever": "For fever: Take rest, drink lots of water and ORS. You can take Paracetamol as per doctor advice. If fever is above 102F for more than 2 days, or you have fits / breath problem, go to nearest hospital immediately. This is general info only, consult a doctor.",
    "cold": "For cold and cough: Drink warm water, take steam inhalation 2 times a day. Take rest. If cough is more than 1 week or you have breathing problem, consult a doctor.",
    "headache": "For headache: Take rest in a dark quiet room, drink water. Avoid phone screen. If headache is very severe, sudden, or with vomiting / vision problem, go to hospital immediately.",
    "stomach": "For stomach pain: Drink warm water, eat light food like rice and curd. Avoid spicy food. If pain is severe, with vomiting or blood, go to hospital immediately.",
    "default": "I heard you. Take rest, drink water, and monitor your symptoms. If you have severe pain, breathing problem, high fever, or vomiting, go to your nearest hospital immediately or call 108. For detailed advice, please consult a doctor. This is general health info only."
}

def get_offline_answer(q):
    q = q.lower()
    for k, v in OFFLINE.items():
        if k in q:
            return v
    return OFFLINE["default"]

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
        if api_key:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("models/gemini-2.0-flash")
            res = model.generate_content(prompt)
            if res.text:
                return res.text
    except Exception as e:
        print("Gemini failed, using offline:", e)
    return get_offline_answer(prompt)

def transcribe_with_wispr_flow(audio_bytes, api_key):
    try:
        if api_key:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("models/gemini-2.0-flash")
            res = model.generate_content([
                "Transcribe this audio exactly. Only return the transcribed text.",
                {"mime_type": "audio/wav", "data": audio_bytes}
            ])
            if res.text:
                return res.text.strip()
    except Exception as e:
        print("Voice failed:", e)
    return "Voice not clear. Please type your question below."
