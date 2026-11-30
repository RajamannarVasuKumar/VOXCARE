# VOXCARE - Emergency and Health Assistant

India Wide Voice-First Emergency and Health Assistant.

Built for **Scaler x Wispr Flow Hackathon - India Runs on Voice**

## Problem
In an emergency, typing is slow and difficult.
Old people and people who cannot type struggle to get help in time.

## Solution - VOXCARE
User speaks in Telugu / Hindi / English.
Voice becomes text - Wispr Flow style voice-to-text.
Gemini reads the text and gives health advice.
Nearest hospital is shown using Latitude and Longitude distance calculation.

## Features

### 1. Emergency Page
- Nearest hospital by GPS distance
- Ambulance number 108
- Hospital phone numbers
- Google Maps search for hospitals
- One-click Emergency Alert

### 2. Health Assistant Page
- Wispr Flow: Speak - Voice to Text - Gemini Answers
- No typing needed
- Works in Telugu, Hindi, English
- Chat history

### 3. India Wide
- Guntur, Vijayawada, Hyderabad, Delhi, Mumbai, Chennai, Bengaluru, Kolkata

## How It Works
1. User Speaks
2. Wispr Flow Listens - Voice to Text
3. Gemini Understands - Gives health advice
4. Nearest Hospital Shows - Latitude / Longitude distance

## Live Demo
- Streamlit App: https://voxcare-tn7vvlba8j8uatlpbg5cl2.streamlit.app/
- Project / GitHub: https://github.com/RajamannarVasuKumar/VOXCARE
- Demo Video: https://youtube.com/shorts/FHEbBEyoHOo?si=nQEK1CukGiMJSPJw

## Tech Stack
- Streamlit
- Python
- Gemini API - For health answers and voice transcription
- Wispr Flow Concept - Voice-to-Text

## How To Run Locally
```bash
pip install -r requirements.txt
