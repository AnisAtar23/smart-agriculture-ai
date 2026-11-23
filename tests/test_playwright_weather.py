import os
import sys
import time
import json
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

TEST_PORT = 4176
DIST_DIR = os.path.abspath("frontend/dist")
SCREENSHOT_DIR = os.path.abspath("docs/features/screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

ARTIFACT_DIR = r"C:\Users\anisa\.gemini\antigravity\brain\f38b037e-ef17-4c22-ad94-ae9ba3d6d278"

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS, PUT, DELETE",
    "Access-Control-Allow-Headers": "*",
}

MOCK_DISTRICTS = [
    {"name": "Pune", "latitude": 18.5204, "longitude": 73.8567},
    {"name": "Nashik", "latitude": 19.9975, "longitude": 73.7898},
    {"name": "Nagpur", "latitude": 21.1458, "longitude": 79.0882},
    {"name": "Kolhapur", "latitude": 16.7050, "longitude": 74.2433},
    {"name": "Solapur", "latitude": 17.6599, "longitude": 75.9064},
    {"name": "Chhatrapati Sambhajinagar", "latitude": 19.8762, "longitude": 75.3433},
]

MOCK_WEATHER_DATA = {
    "status": "success",
    "district": "Nashik",
    "latitude": 19.9975,
    "longitude": 73.7898,
    "source": "Open-Meteo High-Resolution Agro Forecast",
    "is_live": True,
    "current": {
        "temp_c": 26.5,
        "humidity_pct": 68.0,
        "wind_speed_kmh": 8.5,
        "rain_probability_pct": 10.0,
        "recent_rain_24h_mm": 0.0,
        "upcoming_rain_48h_mm": 0.0,
        "et0_mm": 4.6,
        "delta_t_c": 4.8,
        "delta_t_status": "Optimal (2-8°C)",
    },
    "daily": [
        {"date": "2026-11-23", "temp_max_c": 30.5, "temp_min_c": 18.0, "precipitation_mm": 0.0, "rain_probability_pct": 10.0, "wind_max_kmh": 9.0},
        {"date": "2026-11-24", "temp_max_c": 31.0, "temp_min_c": 18.5, "precipitation_mm": 0.0, "rain_probability_pct": 10.0, "wind_max_kmh": 8.5},
        {"date": "2026-11-25", "temp_max_c": 30.0, "temp_min_c": 19.0, "precipitation_mm": 0.0, "rain_probability_pct": 15.0, "wind_max_kmh": 10.0},
        {"date": "2026-11-26", "temp_max_c": 29.5, "temp_min_c": 17.5, "precipitation_mm": 0.0, "rain_probability_pct": 5.0, "wind_max_kmh": 7.5},
        {"date": "2026-11-27", "temp_max_c": 31.5, "temp_min_c": 18.0, "precipitation_mm": 0.0, "rain_probability_pct": 10.0, "wind_max_kmh": 8.0},
        {"date": "2026-11-28", "temp_max_c": 32.0, "temp_min_c": 19.0, "precipitation_mm": 0.0, "rain_probability_pct": 10.0, "wind_max_kmh": 9.5},
        {"date": "2026-11-29", "temp_max_c": 31.0, "temp_min_c": 18.0, "precipitation_mm": 0.0, "rain_probability_pct": 5.0, "wind_max_kmh": 8.0},
    ],
    "hourly": [
        {
            "time": f"2026-11-23 {h:02d}:00",
            "temp_c": round(21.0 + (h * 0.7 if h <= 14 else (28 - h) * 0.7), 1),
            "humidity_pct": max(35.0, min(85.0, 80.0 - (h * 2.5 if h <= 14 else (28 - h) * 2.5))),
            "rain_probability_pct": 5.0 if h < 18 else 15.0,
            "precipitation_mm": 0.0,
            "wind_speed_kmh": round(6.0 + (h * 0.25), 1),
            "delta_t_c": round(3.5 + (h * 0.2 if h <= 14 else 2.5), 1),
            "spray_suitability": "green" if 6 <= h <= 10 or 16 <= h <= 19 else ("amber" if 11 <= h <= 15 else "green"),
            "spray_reason": "Ideal foliar application conditions: Delta-T in 2-8°C sweet spot, gentle wind, zero rain risk."
            if (6 <= h <= 10 or 16 <= h <= 19)
            else "Droplets will evaporate too fast in warm mid-day air (Delta-T elevated); spray early morning.",
        }
        for h in range(36)
    ],
    "advice": {
        "crop_context": {
            "crop": "Tomato",
            "growth_stage": "Flowering",
            "active_disease": "Late Blight",
        },
        "spray": {
            "status": "green",
            "badge": "Safe to Spray",
            "title": "Foliar Spraying Suitability",
            "delta_t_c": 4.8,
            "delta_t_status": "Optimal (2-8°C)",
            "wind_speed_kmh": 8.5,
            "rain_risk_pct": 10.0,
            "plain_reason": "Ideal foliar application conditions: Delta-T is within the 2-8°C absorption sweet spot (4.8°C), gentle wind ensures turbulent leaf deposition without drift, and zero rain risk in the next 24 hours.",
            "best_window": "Next optimal window: Today 06:30 AM - 09:30 AM (Temp: 22.5°C, RH: 68%, Delta-T: 4.5°C, Wind: 6.8 km/h).",
        },
        "irrigation": {
            "status": "critical",
            "title": "Critical Stage Irrigation Needed",
            "plain_reason": "High crop water consumption (ET0: 4.6 mm/day) during the moisture-sensitive Flowering stage of Tomato. Maintain adequate root moisture to prevent blossom drop.",
            "et0_mm": 4.6,
            "recent_rain_mm": 0.0,
            "upcoming_rain_mm": 0.0,
        },
        "fieldwork": {
            "status": "favorable",
            "title": "Favorable Field Operations",
            "plain_reason": "Field conditions and weather are optimal for manual weeding, fertilizer top-dressing, and intercultural operations in Tomato plots.",
            "mud_risk": "Low",
            "heat_risk": "Moderate",
        },
        "disease_risk": {
            "pathogen": "Late Blight",
            "disease_score": 0.65,
            "risk_level": "Moderate",
            "title": "Late Blight Risk: Moderate",
            "plain_reason": "Warm daytime temperature accelerates fungal spore activity. High evening relative humidity maintains foliar moisture required for zoospore germination.",
            "action_steps": [
                "Moderate suitability for Late Blight development.",
                "Monitor relative humidity trends and inspect lower leaves every 48 hours for water-soaked lesions.",
                "Avoid overhead sprinkler irrigation to keep tomato leaf canopies dry.",
            ],
        },
    },
}


class UnifiedAppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIST_DIR, **kwargs)

    def do_OPTIONS(self):
        self.send_response(200)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()

    def do_GET(self):
        url_path = self.path.split("?")[0]

        if url_path == "/api/v1/weather/forecast":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(MOCK_WEATHER_DATA).encode("utf-8"))
            return

        elif url_path == "/api/v1/weather/districts":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(MOCK_DISTRICTS).encode("utf-8"))
            return

        elif url_path.startswith("/api/"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b"[]")
            return

        # SPA routing fallback
        requested_file = os.path.join(DIST_DIR, url_path.lstrip("/"))
        if not os.path.exists(requested_file) or os.path.isdir(requested_file):
            self.path = "/index.html"

        super().do_GET()


def run_server():
    server = HTTPServer(("127.0.0.1", TEST_PORT), UnifiedAppHandler)
    server.serve_forever()


def capture_weather_screenshots():
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(1.0)

    print("Started mock test server on port", TEST_PORT)

    viewports = [
        {"name": "360px", "width": 360, "height": 800},
        {"name": "768px", "width": 768, "height": 1024},
        {"name": "1366px", "width": 1366, "height": 900},
    ]

    with sync_playwright() as p:
        chrome_path = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
        if os.path.exists(chrome_path):
            browser = p.chromium.launch(executable_path=chrome_path, headless=True)
        else:
            browser = p.chromium.launch(headless=True)

        for vp in viewports:
            context = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]})
            page = context.new_page()

            # Intercept any API requests to /api/v1/
            def route_handler(route):
                url = route.request.url
                if "weather/districts" in url:
                    route.fulfill(
                        status=200,
                        headers=CORS_HEADERS,
                        body=json.dumps(MOCK_DISTRICTS),
                    )
                elif "weather/forecast" in url:
                    route.fulfill(
                        status=200,
                        headers=CORS_HEADERS,
                        body=json.dumps(MOCK_WEATHER_DATA),
                    )
                elif "/api/" in url:
                    route.fulfill(
                        status=200,
                        headers=CORS_HEADERS,
                        body=b"[]",
                    )
                else:
                    route.continue_()

            page.route(lambda url: "/api/" in url, route_handler)

            # Navigate directly to weather page
            page.goto(f"http://127.0.0.1:{TEST_PORT}/weather", wait_until="networkidle")
            time.sleep(1.5)

            # Ensure weather card loaded
            page.wait_for_selector(".weather-hero-card", timeout=8000)

            screenshot_filename = f"weather_post_fix_{vp['name']}.png"
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_filename)
            page.screenshot(path=screenshot_path, full_page=True)
            print(f"Captured {screenshot_path}")

            # Copy to artifacts directory
            if os.path.exists(ARTIFACT_DIR):
                art_dest = os.path.join(ARTIFACT_DIR, screenshot_filename)
                shutil.copyfile(screenshot_path, art_dest)
                print(f"Copied to artifact: {art_dest}")

            context.close()
        browser.close()

    print("Playwright weather screenshots completed successfully!")


if __name__ == "__main__":
    capture_weather_screenshots()
