import os
import sys
import time
import json
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

TEST_PORT = 4177
DIST_DIR = os.path.abspath("frontend/dist")
SCREENSHOT_DIR = os.path.abspath("docs/features/screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

ARTIFACT_DIR = r"C:\Users\anisa\.gemini\antigravity\brain\f38b037e-ef17-4c22-ad94-ae9ba3d6d278"

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS, PUT, DELETE",
    "Access-Control-Allow-Headers": "*",
}

MOCK_WEATHER = {
    "status": "success",
    "district": "Nashik",
    "current": {
        "temp_c": 26.5,
        "humidity_pct": 68.0,
        "wind_speed_kmh": 8.5,
        "rain_probability_pct": 10.0,
        "delta_t_c": 4.8,
        "delta_t_status": "Optimal (2-8°C)",
    },
    "advice": {
        "spray": {
            "status": "green",
            "delta_t_c": 4.8,
            "best_window": "Today 06:30 AM - 09:30 AM (Temp: 22.5°C, RH: 68%, Delta-T: 4.8°C)",
        }
    }
}

MOCK_MANDI = {
    "total": 14,
    "items": [
        {
            "id": 1,
            "market": "Pimpalgaon Baswant APMC",
            "commodity": "Tomato",
            "modal_price": 2800,
            "min_price": 1800,
            "max_price": 3200,
            "price_per_kg": 28.0,
            "arrival_date": "2026-11-20",
        }
    ]
}

job_counter = {}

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
            self.wfile.write(json.dumps(MOCK_WEATHER).encode("utf-8"))
            return

        elif url_path == "/api/v1/mandi/prices":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(MOCK_MANDI).encode("utf-8"))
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


def setup_interceptions(page, poll_tracker):
    def route_handler(route):
        url = route.request.url

        if "weather" in url:
            route.fulfill(status=200, headers=CORS_HEADERS, body=json.dumps(MOCK_WEATHER))
            return
        elif "mandi" in url:
            route.fulfill(status=200, headers=CORS_HEADERS, body=json.dumps(MOCK_MANDI))
            return
        elif "diagnosis/jobs" in url:
            count = poll_tracker.get("jobs", 0) + 1
            poll_tracker["jobs"] = count

            if count < 2:
                route.fulfill(
                    status=200,
                    headers=CORS_HEADERS,
                    body=json.dumps({
                        "job_id": "test-diag-job-1",
                        "status": "processing",
                        "stage": "crop_id",
                        "stages": [
                            {"id": "photo_quality", "state": "done", "label": "Photo quality check"},
                            {"id": "crop_id", "state": "active", "label": "Crop identification"},
                            {"id": "disease_analysis", "state": "pending", "label": "Disease analysis"},
                            {"id": "weather_check", "state": "pending", "label": "Local weather check"},
                            {"id": "treatment_advice", "state": "pending", "label": "Treatment advice"},
                        ],
                    }),
                )
            else:
                route.fulfill(
                    status=200,
                    headers=CORS_HEADERS,
                    body=json.dumps({
                        "job_id": "test-diag-job-1",
                        "status": "completed",
                        "stage": "completed",
                        "stages": [
                            {"id": "photo_quality", "state": "done", "label": "Photo quality check"},
                            {"id": "crop_id", "state": "done", "label": "Crop identification"},
                            {"id": "disease_analysis", "state": "done", "label": "Disease analysis"},
                            {"id": "weather_check", "state": "done", "label": "Local weather check"},
                            {"id": "treatment_advice", "state": "done", "label": "Treatment advice"},
                        ],
                        "result": {
                            "predicted_class": "Tomato Early Blight",
                            "confidence": 0.94,
                            "crop_name": "Tomato",
                            "pathogen": "Alternaria solani",
                            "is_healthy": False,
                            "severity_level": "Moderate",
                            "treatment": "Apply Mancozeb 75% WP @ 2.5g/L water.",
                            "direct_answer": "Tomato Early Blight identified with concentric necrotic rings.",
                        },
                    }),
                )
            return
        elif "diagnosis" in url:
            route.fulfill(
                status=200,
                headers=CORS_HEADERS,
                body=json.dumps({
                    "predicted_class": "Tomato Early Blight",
                    "confidence": 0.94,
                    "crop_name": "Tomato",
                    "pathogen": "Alternaria solani",
                    "is_healthy": False,
                    "severity_level": "Moderate",
                    "treatment": "Apply Mancozeb 75% WP @ 2.5g/L water.",
                    "direct_answer": "Tomato Early Blight identified with concentric necrotic rings.",
                }),
            )
            return
        elif "/api/" in url:
            route.fulfill(status=200, headers=CORS_HEADERS, body=b"[]")
            return
        else:
            route.continue_()

    page.route(lambda url: "/api/" in url, route_handler)


def capture_diagnosis_screenshots():
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(1.0)

    print("Started mock test server on port", TEST_PORT)

    viewports = [
        {"name": "360px", "width": 360, "height": 800},
        {"name": "768px", "width": 768, "height": 1024},
        {"name": "1366px", "width": 1366, "height": 900},
    ]

    sample_leaf_path = os.path.abspath("backend/tests/sample_leaf.jpg")

    with sync_playwright() as p:
        chrome_path = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
        if os.path.exists(chrome_path):
            browser = p.chromium.launch(executable_path=chrome_path, headless=True)
        else:
            browser = p.chromium.launch(headless=True)

        for vp in viewports:
            poll_tracker = {}
            context = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]})
            page = context.new_page()

            page.on("console", lambda msg: print(f"[{vp['name']} CONSOLE] {msg.text}"))
            page.on("pageerror", lambda err: print(f"[{vp['name']} ERROR] {err}"))

            setup_interceptions(page, poll_tracker)

            # Navigate to diagnosis page
            page.goto(f"http://127.0.0.1:{TEST_PORT}/diagnosis", wait_until="networkidle")
            page.wait_for_selector("h1:has-text('AI CROP DIAGNOSIS')", timeout=6000)

            # Upload leaf image file to trigger diagnosis pipeline
            file_input = page.wait_for_selector("input[type='file']", state="attached", timeout=5000)
            file_input.set_input_files(sample_leaf_path)

            # Wait for thinking popup to finish and results to render
            page.wait_for_selector(".diagnosis-result-section", timeout=12000)
            page.wait_for_selector("text=What To Do Now", timeout=8000)
            page.wait_for_selector("text=Recommended Treatment Options", timeout=8000)
            page.wait_for_selector("text=Foliar Spray & Microclimate Safety Window", timeout=8000)

            time.sleep(1.0)

            screenshot_filename = f"diagnosis_post_fix_{vp['name']}.png"
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_filename)
            page.screenshot(path=screenshot_path, full_page=True)
            print(f"Captured {screenshot_path} for {vp['name']}")

            if os.path.exists(ARTIFACT_DIR):
                art_dest = os.path.join(ARTIFACT_DIR, screenshot_filename)
                shutil.copyfile(screenshot_path, art_dest)
                print(f"Copied to artifact: {art_dest}")

            context.close()

        # Run verification checks on desktop
        desktop_poll = {}
        desktop_ctx = browser.new_context(viewport={"width": 1366, "height": 900})
        dp = desktop_ctx.new_page()
        setup_interceptions(dp, desktop_poll)
        dp.goto(f"http://127.0.0.1:{TEST_PORT}/diagnosis", wait_until="networkidle")
        file_input = dp.wait_for_selector("input[type='file']", state="attached", timeout=5000)
        file_input.set_input_files(sample_leaf_path)
        dp.wait_for_selector(".diagnosis-result-section", timeout=12000)

        # 1. Verify Treatment Tabs switch smoothly
        dp.locator("button:has-text('Biological')").click()
        dp.wait_for_selector("text=Trichoderma viride", timeout=3000)
        dp.locator("button:has-text('Chemical')").click()
        dp.wait_for_selector("text=Mancozeb 75% WP", timeout=3000)
        dp.locator("button:has-text('Mixed')").click()
        dp.wait_for_selector("text=Integrated Pest Management", timeout=3000)
        print("  [PASS] Treatment tabs (Organic, Biological, Chemical, Mixed) switch smoothly")

        # 2. Verify Weather link and Mandi link
        weather_btn = dp.locator("button:has-text('Open 48-Hour Hourly Spray Timeline')")
        assert weather_btn.is_visible()
        mandi_btn = dp.locator("button:has-text('Check All Mandis for')")
        assert mandi_btn.is_visible()
        print("  [PASS] Weather window CTA and Mandi price CTA verified")

        # 3. Verify Feedback submission
        up_btn = dp.locator("button:has-text('Yes, Accurate')")
        assert up_btn.is_visible()
        up_btn.click()
        dp.wait_for_selector("text=Thank you for your feedback!", timeout=3000)
        print("  [PASS] Farmer feedback thumbs up recorded and acknowledged")

        desktop_ctx.close()
        browser.close()

    print("\nALL PLAYWRIGHT DIAGNOSIS RESULT TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    capture_diagnosis_screenshots()
