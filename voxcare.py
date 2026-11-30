# voxcare.py - VOXCARE AI Backend - India Wide
import os, math, json, requests
from google import genai

CITIES = {
    "Guntur": (16.3067, 80.4365), "Hyderabad": (17.3850, 78.4867),
    "Vijayawada": (16.5062, 80.6480), "Vizag": (17.6868, 83.2185),
    "Chennai": (13.0827, 80.2707), "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777), "Delhi": (28.7041, 77.1025),
    "Kolkata": (22.5726, 88.3639)
}

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return 2*R*math.asin(math.sqrt(a))

def load_hospitals():
    try:
        with open("hospitals.json") as f:
            return json.load(f)
    except:
        return []

def get_sorted_hospitals(lat, lon):
    data = load_hospitals()
    for h in data:
        h["distance_km"] = round(haversine(lat, lon, h["lat"], h["lon"]), 2)
    return sorted(data, key=lambda x: x["distance_km"])

def ask_gemini(prompt, api_key):
    if not api_key:
        return "API Key ledu. Gemini ki connect avvaledu. Dayachesi .env lo GEMINI_API_KEY pettu."
    try:
        client = genai.Client(api_key=api_key)
        res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return res.text
    except Exception as e:
        return f"Gemini error: {e}"
