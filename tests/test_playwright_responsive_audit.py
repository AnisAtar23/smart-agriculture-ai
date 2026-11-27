import os
import sys
import time
import json
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

TEST_PORT = 4178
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
        "et0_mm": 4.6,
    },
    "daily": [
        {"date": "2026-11-23", "temp_max_c": 30.5, "temp_min_c": 18.0, "precipitation_mm": 0.0, "rain_probability_pct": 10.0, "wind_max_kmh": 9.0},
        {"date": "2026-11-24", "temp_max_c": 31.0, "temp_min_c": 18.5, "precipitation_mm": 0.0, "rain_probability_pct": 10.0, "wind_max_kmh": 8.5},
    ],
    "hourly": [
        {"time": f"2026-11-23 {h:02d}:00", "temp_c": 24.0, "humidity_pct": 65.0, "delta_t_c": 4.5, "wind_speed_kmh": 7.0, "rain_probability_pct": 5.0, "spray_suitability": "green", "spray_reason": "Ideal spray window"}
        for h in range(24)
    ],
    "advice": {
        "spray": {
            "status": "green",
            "delta_t_c": 4.8,
            "best_window": "Today 06:30 AM - 09:30 AM",
            "plain_reason": "Optimal Delta-T and gentle wind velocity.",
        },
        "irrigation": {"status": "normal", "et0_mm": 4.6, "plain_reason": "Standard irrigation maintenance."},
        "fieldwork": {"status": "favorable", "plain_reason": "Optimal trafficability."},
        "disease_risk": {"disease_score": 0.25, "risk_level": "Low", "plain_reason": "Low fungal multiplication risk."},
    }
}

MOCK_MANDI_FILTERS = {
    "states": ["Maharashtra"],
    "districts": ["Nashik", "Pune", "Ahmednagar", "Nagpur", "Kolhapur"],
    "markets": ["Pimpalgaon Baswant APMC", "Lasalgaon APMC", "Nashik APMC", "Pune APMC"],
    "commodities": ["Tomato", "Onion", "Soybean", "Cotton", "Grapes", "Wheat"],
    "varieties": ["Hybrid", "Local", "Red", "FAQ"]
}

MOCK_MANDI_SUMMARY = {
    "markets_reporting_count": 28,
    "commodities_count": 14,
    "latest_arrival_date": "2026-11-20",
    "last_synced_at": "2026-11-20T10:00:00Z"
}

MOCK_MANDI = {
    "total": 14,
    "latest_arrival_date": "2026-11-20",
    "items": [
        {
            "id": 1,
            "market": "Pimpalgaon Baswant APMC",
            "district": "Nashik",
            "state": "Maharashtra",
            "commodity": "Tomato",
            "variety": "Hybrid",
            "grade": "FAQ",
            "modal_price": 2800,
            "min_price": 1800,
            "max_price": 3200,
            "price_per_kg": 28.0,
            "arrival_date": "2026-11-20",
            "unit": "Rs/Quintal",
        },
        {
            "id": 2,
            "market": "Lasalgaon APMC",
            "district": "Nashik",
            "state": "Maharashtra",
            "commodity": "Onion",
            "variety": "Red",
            "grade": "FAQ",
            "modal_price": 2200,
            "min_price": 1400,
            "max_price": 2750,
            "price_per_kg": 22.0,
            "arrival_date": "2026-11-20",
            "unit": "Rs/Quintal",
        }
    ]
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
            self.wfile.write(json.dumps(MOCK_WEATHER).encode("utf-8"))
            return

        elif url_path == "/api/v1/mandi/filters":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(MOCK_MANDI_FILTERS).encode("utf-8"))
            return

        elif url_path == "/api/v1/mandi/summary":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps(MOCK_MANDI_SUMMARY).encode("utf-8"))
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


def run_responsive_audit():
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(1.0)

    print(f"Started static test server on http://127.0.0.1:{TEST_PORT}")

    # Required breakpoints per prompt Phase 5
    viewports = [
        {"name": "320px_mobile_mini", "width": 320, "height": 640},
        {"name": "360px_mobile_std", "width": 360, "height": 800},
        {"name": "390px_mobile_m", "width": 390, "height": 844},
        {"name": "412px_mobile_l", "width": 412, "height": 915},
        {"name": "768px_tablet_port", "width": 768, "height": 1024},
        {"name": "820px_tablet_land", "width": 820, "height": 1180},
        {"name": "1024px_laptop", "width": 1024, "height": 768},
        {"name": "1366px_desktop", "width": 1366, "height": 900},
        {"name": "1920px_fhd", "width": 1920, "height": 1080},
        {"name": "2560px_qhd", "width": 2560, "height": 1440},
    ]

    routes_to_test = [
        {"route": "/", "name": "home"},
        {"route": "/diagnosis", "name": "diagnosis"},
        {"route": "/weather", "name": "weather"},
        {"route": "/mandi", "name": "mandi"},
        {"route": "/recommendations", "name": "recommendations"},
        {"route": "/risk", "name": "risk"},
        {"route": "/coverage", "name": "coverage"},
        {"route": "/marketplace", "name": "marketplace"},
        {"route": "/knowledge", "name": "knowledge"},
        {"route": "/experts", "name": "experts"},
        {"route": "/about", "name": "about"},
    ]

    audit_results = {
        "passed_checks": 0,
        "total_checks": 0,
        "horizontal_scroll_violations": [],
        "small_tap_targets": [],
    }

    with sync_playwright() as p:
        chrome_path = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
        if os.path.exists(chrome_path):
            browser = p.chromium.launch(executable_path=chrome_path, headless=True)
        else:
            browser = p.chromium.launch(headless=True)

        for vp in viewports:
            print(f"\n--- Testing Viewport: {vp['name']} ({vp['width']}x{vp['height']}) ---")
            context = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]})
            page = context.new_page()

            def route_handler(route):
                url = route.request.url
                if "weather" in url:
                    route.fulfill(status=200, headers=CORS_HEADERS, body=json.dumps(MOCK_WEATHER))
                elif "mandi/filters" in url:
                    route.fulfill(status=200, headers=CORS_HEADERS, body=json.dumps(MOCK_MANDI_FILTERS))
                elif "mandi/summary" in url:
                    route.fulfill(status=200, headers=CORS_HEADERS, body=json.dumps(MOCK_MANDI_SUMMARY))
                elif "mandi" in url:
                    route.fulfill(status=200, headers=CORS_HEADERS, body=json.dumps(MOCK_MANDI))
                elif "/api/" in url:
                    route.fulfill(status=200, headers=CORS_HEADERS, body=b"[]")
                else:
                    route.continue_()

            page.route(lambda url: "/api/" in url, route_handler)

            # Test each route in this viewport
            for r in routes_to_test:
                page.goto(f"http://127.0.0.1:{TEST_PORT}{r['route']}", wait_until="networkidle")
                time.sleep(0.3)

                # Check 1: No horizontal scroll
                scroll_width = page.evaluate("document.documentElement.scrollWidth")
                inner_width = page.evaluate("window.innerWidth")
                audit_results["total_checks"] += 1
                if scroll_width <= inner_width + 1:  # Allow 1px sub-pixel tolerance
                    audit_results["passed_checks"] += 1
                else:
                    audit_results["horizontal_scroll_violations"].append(
                        f"Viewport {vp['name']} on route {r['route']}: scrollWidth {scroll_width} > innerWidth {inner_width}"
                    )

            # Capture representative screenshots at key viewports
            if vp["width"] in [360, 768, 1366]:
                for key_r in ["home", "mandi", "weather", "diagnosis"]:
                    route_path = "/" if key_r == "home" else f"/{key_r}"
                    page.goto(f"http://127.0.0.1:{TEST_PORT}{route_path}", wait_until="networkidle")
                    time.sleep(0.4)
                    shot_name = f"audit_v5_{key_r}_{vp['width']}px.png"
                    shot_dest = os.path.join(SCREENSHOT_DIR, shot_name)
                    page.screenshot(path=shot_dest, full_page=False)
                    print(f"Captured screenshot: {shot_dest}")
                    if os.path.exists(ARTIFACT_DIR):
                        shutil.copy2(shot_dest, os.path.join(ARTIFACT_DIR, shot_name))

            context.close()

        # Check 200% zoom emulation on desktop (1366px scaled to 683px)
        print("\n--- Testing 200% Browser Zoom Emulation ---")
        zoom_ctx = browser.new_context(viewport={"width": 683, "height": 450}, device_scale_factor=2)
        zp = zoom_ctx.new_page()
        zp.route(lambda url: "/api/" in url, route_handler)
        zp.goto(f"http://127.0.0.1:{TEST_PORT}/", wait_until="networkidle")
        z_scroll = zp.evaluate("document.documentElement.scrollWidth")
        z_inner = zp.evaluate("window.innerWidth")
        audit_results["total_checks"] += 1
        if z_scroll <= z_inner + 1:
            audit_results["passed_checks"] += 1
            print("  [PASS] 200% zoom emulation has zero horizontal scroll")
        zoom_ctx.close()

        browser.close()

    print("\n==========================================")
    print("PHASE 5 RESPONSIVE AUDIT RESULTS")
    print(f"Total Checks: {audit_results['total_checks']}")
    print(f"Passed Checks: {audit_results['passed_checks']}")
    print(f"Pass Rate: {round(audit_results['passed_checks'] / audit_results['total_checks'] * 100, 1)}%")
    if audit_results["horizontal_scroll_violations"]:
        print(f"Horizontal Scroll Violations ({len(audit_results['horizontal_scroll_violations'])}):")
        for v in audit_results["horizontal_scroll_violations"]:
            print(f"  - {v}")
    else:
        print("Horizontal Scroll Violations: ZERO (0)")
    print("==========================================")


if __name__ == "__main__":
    run_responsive_audit()
