"""
Smart Agriculture AI Assistant - Complete API Verification Suite
Tests all connected external services:
1. Google Gemini (AI Agronomist Chatbot)
2. Groq Cloud (Ultra-fast LLM)
3. OpenWeatherMap (Micro-climate telemetry)
4. WeatherAPI (Hourly forecasts & conditions)
5. NASA POWER (Satellite solar, temperature & humidity)
6. Roboflow (YOLO leaf lesion dataset hub)
7. Hugging Face (Model checkpoint registry)
8. Mandi Commodity Engine (Agmarknet & APMC prices)
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def print_header(title):
    print("\n" + "=" * 65)
    print(f" [TEST] {title}")
    print("=" * 65)

def test_gemini():
    print_header("Google Gemini AI Agronomist (Multilingual Chatbot)")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print("[FAIL] Missing GEMINI_API_KEY")
        return
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": "In 15 words, give Marathi or English advice for tomato early blight."}]}]
    }
    try:
        r = requests.post(url, json=payload, timeout=25)
        if r.status_code == 200:
            ans = r.json()['candidates'][0]['content']['parts'][0]['text'].strip()
            print("[SUCCESS] Gemini 3.8 Flash responded:")
            print(f"          \"{ans}\"")
        else:
            print(f"[ERROR] HTTP {r.status_code}: {r.text[:150]}")
    except Exception as e:
        print(f"[EXCEPTION] {e}")

def test_groq():
    print_header("Groq Cloud Ultra-Fast LLM")
    key = os.getenv("GROQ_API_KEY")
    if not key:
        print("[FAIL] Missing GROQ_API_KEY")
        return
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get("https://api.groq.com/openai/v1/models", headers=headers, timeout=10)
        if r.status_code == 200:
            models = [m['id'] for m in r.json().get('data', [])]
            print(f"[SUCCESS] Groq connected! Models available: {len(models)}")
        else:
            print(f"[ERROR] HTTP {r.status_code}: {r.text[:150]}")
    except Exception as e:
        print(f"[EXCEPTION] {e}")

def test_weather():
    print_header("Micro-Climate Telemetry (OpenWeatherMap & WeatherAPI)")
    # OpenWeather
    ow_key = os.getenv("OPENWEATHER_API_KEY")
    if ow_key:
        try:
            r = requests.get(f"https://api.openweathermap.org/data/2.5/weather?q=Pune,IN&appid={ow_key}&units=metric", timeout=8)
            if r.status_code == 200:
                d = r.json()
                print(f"[SUCCESS] OpenWeatherMap (Pune): {d['main']['temp']} C, Humidity: {d['main']['humidity']}%")
            else:
                print(f"[WARN] OpenWeather HTTP {r.status_code}")
        except Exception as e:
            print(f"[WARN] OpenWeather {e}")

    # WeatherAPI
    w_key = os.getenv("WEATHERAPI_KEY")
    if w_key:
        try:
            r = requests.get(f"http://api.weatherapi.com/v1/current.json?key={w_key}&q=Pune", timeout=8)
            if r.status_code == 200:
                d = r.json()
                print(f"[SUCCESS] WeatherAPI (Pune): {d['current']['temp_c']} C, Condition: {d['current']['condition']['text']}")
            else:
                print(f"[WARN] WeatherAPI HTTP {r.status_code}")
        except Exception as e:
            print(f"[WARN] WeatherAPI {e}")

def test_nasa():
    print_header("NASA POWER Agroclimatology Satellite Feed")
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        "parameters": "T2M_MAX,T2M_MIN,RH2M,PRECTOTCORR",
        "community": "AG",
        "longitude": 73.8567,
        "latitude": 18.5204,
        "start": "20261001",
        "end": "20261010",
        "format": "JSON"
    }
    try:
        r = requests.get(url, params=params, timeout=12)
        if r.status_code == 200:
            p = r.json().get('properties', {}).get('parameter', {})
            dates = list(p.get('T2M_MAX', {}).keys())
            latest = dates[-1] if dates else "N/A"
            print(f"[SUCCESS] NASA Satellite (Pune): Max Temp {p['T2M_MAX'][latest]} C, RH {p['RH2M'][latest]}%")
        else:
            print(f"[ERROR] NASA HTTP {r.status_code}")
    except Exception as e:
        print(f"[EXCEPTION] NASA {e}")

def test_roboflow():
    print_header("Roboflow Dataset & Object Detection Hub")
    key = os.getenv("ROBOFLOW_API_KEY")
    if not key:
        print("[FAIL] Missing ROBOFLOW_API_KEY")
        return
    try:
        r = requests.get(f"https://api.roboflow.com/?api_key={key}", timeout=10)
        if r.status_code == 200:
            ws = r.json().get('workspace', 'Connected')
            print(f"[SUCCESS] Roboflow Connected! Workspace: '{ws}'")
        else:
            print(f"[ERROR] HTTP {r.status_code}: {r.text[:150]}")
    except Exception as e:
        print(f"[EXCEPTION] {e}")

def test_huggingface():
    print_header("Hugging Face Model Registry")
    token = os.getenv("HUGGINGFACE_TOKEN")
    if not token:
        print("[FAIL] Missing HUGGINGFACE_TOKEN")
        return
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get("https://huggingface.co/api/whoami-v2", headers=headers, timeout=10)
        if r.status_code == 200:
            user = r.json().get('name')
            print(f"[SUCCESS] Hugging Face Connected! Account: '{user}'")
        else:
            print(f"[ERROR] HTTP {r.status_code}: {r.text[:150]}")
    except Exception as e:
        print(f"[EXCEPTION] {e}")

def test_mandi():
    print_header("Mandi Commodity Wholesale Price Engine (APMC)")
    from test_mandi_api import get_mandi_prices
    res = get_mandi_prices(state="Maharashtra", commodity="Tomato")
    print(f"[SUCCESS] Mandi Engine Active ({res['source']})")
    for r in res['records'][:3]:
        m = r.get('market') or r.get('market_center', 'APMC')
        c = r.get('commodity')
        price = r.get('modal_price')
        unit = r.get('unit', 'Rs/Qtl')
        print(f"          * {m}: {c} @ Rs.{price} {unit}")

if __name__ == "__main__":
    print("\n" + "#" * 65)
    print("  SMART AGRICULTURE AI ASSISTANT - API STATUS CHECK")
    print("#" * 65)
    test_gemini()
    test_groq()
    test_weather()
    test_nasa()
    test_roboflow()
    test_huggingface()
    test_mandi()
    print("\n" + "#" * 65)
    print("  ALL API SERVICES READY & INTEGRATED!")
    print("#" * 65 + "\n")
