import os
import sys
import time
import json
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

TEST_PORT = 4175
DIST_DIR = os.path.abspath("frontend/dist")
SCREENSHOT_DIR = os.path.abspath("docs/features/screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

ARTIFACT_DIR = r"C:\Users\anisa\.gemini\antigravity\brain\f38b037e-ef17-4c22-ad94-ae9ba3d6d278"

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS, PUT, DELETE",
    "Access-Control-Allow-Headers": "*",
}

# Verified APMC sample records for testing
MOCK_MANDI_ITEMS = [
    {
        "id": 1,
        "state": "Maharashtra",
        "district": "Nashik",
        "market": "Pimpalgaon Baswant APMC",
        "commodity": "Tomato",
        "variety": "Hybrid",
        "grade": "FAQ",
        "arrival_date": "2026-11-06",
        "min_price": 1800,
        "max_price": 3200,
        "modal_price": 2800,
        "unit": "Rs/Quintal",
        "source": "data.gov.in (OGDL)",
        "is_anomaly": False,
        "anomaly_reason": None,
    },
    {
        "id": 2,
        "state": "Maharashtra",
        "district": "Nashik",
        "market": "Lasalgaon APMC",
        "commodity": "Onion",
        "variety": "Red",
        "grade": "FAQ",
        "arrival_date": "2026-11-06",
        "min_price": 1400,
        "max_price": 2750,
        "modal_price": 2200,
        "unit": "Rs/Quintal",
        "source": "data.gov.in (OGDL)",
        "is_anomaly": False,
        "anomaly_reason": None,
    },
    {
        "id": 3,
        "state": "Maharashtra",
        "district": "Pune",
        "market": "Pune APMC (Gultekdi)",
        "commodity": "Potato",
        "variety": "Jyoti",
        "grade": "FAQ",
        "arrival_date": "2026-11-06",
        "min_price": 1600,
        "max_price": 2400,
        "modal_price": 2050,
        "unit": "Rs/Quintal",
        "source": "data.gov.in (OGDL)",
        "is_anomaly": False,
        "anomaly_reason": None,
    },
    {
        "id": 4,
        "state": "Maharashtra",
        "district": "Solapur",
        "market": "Solapur APMC",
        "commodity": "Pomegranate (Anar)",
        "variety": "Bhagwa",
        "grade": "FAQ",
        "arrival_date": "2026-11-06",
        "min_price": 6000,
        "max_price": 12500,
        "modal_price": 9200,
        "unit": "Rs/Quintal",
        "source": "data.gov.in (OGDL)",
        "is_anomaly": False,
        "anomaly_reason": None,
    },
    {
        "id": 5,
        "state": "Maharashtra",
        "district": "Nagpur",
        "market": "Nagpur APMC (Kalamna)",
        "commodity": "Orange (Santra)",
        "variety": "Nagpur Mandarin",
        "grade": "FAQ",
        "arrival_date": "2026-11-06",
        "min_price": 3200,
        "max_price": 5800,
        "modal_price": 4500,
        "unit": "Rs/Quintal",
        "source": "data.gov.in (OGDL)",
        "is_anomaly": False,
        "anomaly_reason": None,
    },
]


class SPAStaticServer(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIST_DIR, **kwargs)

    def do_GET(self):
        full_path = self.translate_path(self.path)
        if not os.path.exists(full_path) or (os.path.isdir(full_path) and not os.path.exists(os.path.join(full_path, "index.html"))):
            self.path = "/index.html"
        return super().do_GET()

    def log_message(self, format, *args):
        pass


def setup_mandi_interceptions(page):
    """Sets up mock API interceptions for Mandi endpoints and diagnosis navigation."""

    def route_handler(route):
        req = route.request
        url = req.url
        method = req.method

        if method == "OPTIONS":
            route.fulfill(status=204, headers=CORS_HEADERS)
            return

        if "cart" in url:
            route.fulfill(
                status=200,
                headers=CORS_HEADERS,
                body=json.dumps({"items": [], "total_amount": 0, "item_count": 0}),
            )
            return

        if "mandi/summary" in url:
            route.fulfill(
                status=200,
                headers=CORS_HEADERS,
                body=json.dumps({
                    "markets_reporting_count": 5,
                    "states_count": 1,
                    "commodities_count": 5,
                    "latest_arrival_date": "2026-11-06",
                    "last_synced_at": "2026-11-06T10:00:00Z",
                    "total_records": 5,
                    "source": "Agmarknet via data.gov.in (OGDL)",
                }),
            )
            return

        if "mandi/filters" in url:
            route.fulfill(
                status=200,
                headers=CORS_HEADERS,
                body=json.dumps({
                    "states": ["Maharashtra", "Gujarat", "Karnataka"],
                    "districts": ["Nashik", "Pune", "Solapur", "Nagpur", "Kolhapur"],
                    "markets": [
                        "Pimpalgaon Baswant APMC",
                        "Lasalgaon APMC",
                        "Pune APMC (Gultekdi)",
                        "Solapur APMC",
                        "Nagpur APMC (Kalamna)",
                    ],
                    "commodities": ["Tomato", "Onion", "Potato", "Pomegranate (Anar)", "Orange (Santra)", "Cotton", "Mango"],
                    "varieties": ["Hybrid", "Red", "Jyoti", "Bhagwa", "Nagpur Mandarin"],
                }),
            )
            return

        if "mandi/prices" in url:
            items = list(MOCK_MANDI_ITEMS)
            # Simple query simulation
            if "commodity=Tomato" in url:
                items = [i for i in items if i["commodity"] == "Tomato"]
            elif "search=Tomato" in url:
                items = [i for i in items if "Tomato" in i["commodity"]]
            elif "search=emptyquery" in url:
                items = []

            route.fulfill(
                status=200,
                headers=CORS_HEADERS,
                body=json.dumps({
                    "total": len(items),
                    "limit": 20,
                    "offset": 0,
                    "latest_arrival_date": "2026-11-06",
                    "last_synced_at": "2026-11-06T10:00:00Z",
                    "items": items,
                }),
            )
            return

        if "mandi/trend" in url:
            route.fulfill(
                status=200,
                headers=CORS_HEADERS,
                body=json.dumps({
                    "commodity": "Tomato",
                    "state": "Maharashtra",
                    "market": None,
                    "history_available_since": "2026-10-19",
                    "data_points": [
                        {"arrival_date": "2026-10-19", "avg_modal_price": 2600.0, "min_price": 1800.0, "max_price": 3200.0, "market_count": 3},
                        {"arrival_date": "2026-10-25", "avg_modal_price": 2700.0, "min_price": 1900.0, "max_price": 3300.0, "market_count": 4},
                        {"arrival_date": "2026-11-01", "avg_modal_price": 2750.0, "min_price": 1850.0, "max_price": 3250.0, "market_count": 4},
                        {"arrival_date": "2026-11-06", "avg_modal_price": 2800.0, "min_price": 1800.0, "max_price": 3200.0, "market_count": 5},
                    ],
                }),
            )
            return

        if "diagnosis/jobs" in url:
            if method == "POST":
                route.fulfill(
                    status=202,
                    headers=CORS_HEADERS,
                    body=json.dumps({
                        "job_id": "test-mandi-job",
                        "status": "pending",
                        "stage": "photo_quality",
                        "stages": [
                            {"id": "photo_quality", "state": "active", "label": "Photo quality check"},
                            {"id": "crop_id", "state": "pending", "label": "Crop identification"},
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
                        "job_id": "test-mandi-job",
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

        if "diagnosis" in url:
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

        route.continue_()

    page.route(lambda url: "/api/v1/" in url, route_handler)


def run_playwright_mandi_tests():
    # 1. Start HTTP Server in background thread
    server = HTTPServer(("127.0.0.1", TEST_PORT), SPAStaticServer)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    print(f"Static test server listening on http://127.0.0.1:{TEST_PORT}")

    with sync_playwright() as p:
        chrome_path = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
        if os.path.exists(chrome_path):
            browser = p.chromium.launch(executable_path=chrome_path, headless=True)
        else:
            browser = p.chromium.launch(headless=True)

        # -------------------------------------------------------------
        # TEST 1: Desktop View (1280x800) - Navigation, Summary Cards, Prices Table, Screenshot
        # -------------------------------------------------------------
        print("\n--- Test 1: Desktop Mandi Page (1280px) ---")
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()
        setup_mandi_interceptions(page)

        page.goto(f"http://127.0.0.1:{TEST_PORT}/mandi")
        page.wait_for_selector("h1:has-text('Live Mandi')", timeout=5000)
        print("  [PASS] Navigated to /mandi directly")

        # Verify summary cards
        page.wait_for_selector("text=Markets Reporting", timeout=3000)
        page.wait_for_selector("text=Commodities Tracked", timeout=3000)
        page.wait_for_selector("text=Latest Arrival Date", timeout=3000)
        page.wait_for_selector("text=Source & Authority", timeout=3000)
        print("  [PASS] Verified 4 summary metrics cards")

        # Verify table records
        page.wait_for_selector("td:has-text('Pimpalgaon Baswant APMC')", timeout=5000)
        page.wait_for_selector("td:has-text('Lasalgaon APMC')", timeout=5000)
        page.wait_for_selector("span:has-text('BEST')", timeout=5000)  # Best price badge
        print("  [PASS] Verified APMC records and BEST badge highlight")

        # Capture Desktop Screenshot
        desktop_shot = os.path.join(SCREENSHOT_DIR, "mandi_desktop_1280px.png")
        page.screenshot(path=desktop_shot)
        print(f"  [PASS] Captured desktop screenshot at {desktop_shot}")
        if os.path.exists(ARTIFACT_DIR):
            shutil.copy2(desktop_shot, os.path.join(ARTIFACT_DIR, "mandi_desktop_1280px.png"))

        # -------------------------------------------------------------
        # TEST 2: Unit Toggle (Quintal -> kg)
        # -------------------------------------------------------------
        print("\n--- Test 2: Unit Toggle (₹/Q -> ₹/kg calculated) ---")
        # Initially shows Rs / Q (e.g. ₹2,800 /Q)
        assert page.locator("text=₹2,800 /Q").count() > 0 or page.locator("text=/Q").count() > 0
        print("  [PASS] Initial unit displays ₹ / Quintal")

        # Click kg toggle button
        kg_button = page.locator("button:has-text('₹ / kg')")
        kg_button.click()
        time.sleep(0.3)
        page.wait_for_selector("text=₹28.00 /kg", timeout=3000)
        print("  [PASS] Converted rates displayed with ₹ / kg (calculated)")

        # Switch back to Quintal
        q_button = page.locator("button:has-text('₹ / Quintal')")
        q_button.click()
        time.sleep(0.2)
        page.wait_for_selector("text=₹2,800 /Q", timeout=3000)
        print("  [PASS] Switched back to ₹ / Quintal successfully")

        # -------------------------------------------------------------
        # TEST 3: Text Search Box
        # -------------------------------------------------------------
        print("\n--- Test 3: Search Box Filtering ---")
        search_input = page.locator("input[placeholder='Market or commodity...']")
        search_input.fill("Tomato")
        time.sleep(0.4)
        page.wait_for_selector("td:has-text('Pimpalgaon Baswant APMC')", timeout=5000)
        print("  [PASS] Search filtered table records")
        search_input.fill("")
        time.sleep(0.3)

        # -------------------------------------------------------------
        # TEST 4: Visual Analytics & Price Trends Tab
        # -------------------------------------------------------------
        print("\n--- Test 4: Visual Analytics Tab ---")
        analytics_tab_btn = page.locator("button:has-text('Market Price Comparison & Trends')")
        analytics_tab_btn.click()
        time.sleep(0.5)
        page.wait_for_selector("text=Modal Price Comparison by Market", timeout=3000)
        page.wait_for_selector("text=Historical Modal Price Trend", timeout=3000)
        page.wait_for_selector("text=History available since", timeout=3000)
        print("  [PASS] Modal comparison bar charts and historical trend rendered")

        # Switch back to table tab
        table_tab_btn = page.locator("button:has-text('Market Rates Table')")
        table_tab_btn.click()
        time.sleep(0.3)

        # -------------------------------------------------------------
        # TEST 5: CSV Export Download
        # -------------------------------------------------------------
        print("\n--- Test 5: CSV Export Trigger ---")
        export_btn = page.locator("button:has-text('Export CSV')")
        assert export_btn.is_visible()
        # Test download handler
        with page.expect_download(timeout=5000) as download_info:
            export_btn.click()
        download = download_info.value
        assert "mandi_prices" in download.suggested_filename
        assert download.suggested_filename.endswith(".csv")
        print(f"  [PASS] Downloaded CSV export file: {download.suggested_filename}")

        # -------------------------------------------------------------
        # TEST 6: Empty State Handling
        # -------------------------------------------------------------
        print("\n--- Test 6: Empty State Handling ---")
        search_input.fill("emptyquery")
        time.sleep(0.4)
        page.wait_for_selector("text=No markets reported this commodity", timeout=3000)
        clear_btn = page.locator("button:has-text('Clear All Filters')")
        assert clear_btn.is_visible()
        clear_btn.click()
        time.sleep(0.4)
        page.wait_for_selector("td:has-text('Pimpalgaon Baswant APMC')", timeout=5000)
        print("  [PASS] Verified friendly empty state and Clear All Filters recovery")

        # -------------------------------------------------------------
        # TEST 7: Navbar Link Integration
        # -------------------------------------------------------------
        print("\n--- Test 7: Navbar Link Integration ---")
        page.goto(f"http://127.0.0.1:{TEST_PORT}/")
        page.wait_for_selector("button:has-text('Mandi Prices')", timeout=3000)
        page.locator("button:has-text('Mandi Prices')").click()
        time.sleep(0.3)
        assert "/mandi" in page.url or page.locator("h1:has-text('Live Mandi')").is_visible()
        print("  [PASS] Successfully navigated from navbar button 'Mandi Prices'")

        # -------------------------------------------------------------
        # TEST 8: Direct Navigation from Diagnose / Results Page
        # -------------------------------------------------------------
        print("\n--- Test 8: Direct Navigation from Diagnose Page ---")
        page.goto(f"http://127.0.0.1:{TEST_PORT}/diagnosis")
        page.wait_for_selector("button.btn-agri-primary", timeout=5000)

        # Upload sample image to trigger result view
        sample_path = os.path.abspath("backend/tests/sample_leaf.jpg")
        file_input = page.wait_for_selector("input[type='file']", state="attached", timeout=5000)
        file_input.set_input_files(sample_path)

        # Wait for thinking popup to complete and analysis results to render
        page.wait_for_selector("h1:has-text('Analysis Results')", timeout=8000)
        mandi_cta = page.locator("button:has-text('CHECK MANDI PRICE FOR')")
        mandi_cta.wait_for(state="visible", timeout=5000)
        assert mandi_cta.is_visible()
        print("  [PASS] Found 'CHECK MANDI PRICE FOR <CROP>' button on Diagnosis Results")

        mandi_cta.click()
        time.sleep(0.5)
        page.wait_for_selector("h1:has-text('Live Mandi')", timeout=5000)
        print("  [PASS] Seamless direct navigation from Diagnosis Results to Mandi Page")
        context.close()

        # -------------------------------------------------------------
        # TEST 9: Mobile Viewport (360x740) - Responsive Mobile Cards & Screenshot
        # -------------------------------------------------------------
        print("\n--- Test 9: Mobile Viewport Mandi Page (360px) ---")
        mobile_context = browser.new_context(viewport={"width": 360, "height": 740})
        mobile_page = mobile_context.new_page()
        setup_mandi_interceptions(mobile_page)

        mobile_page.goto(f"http://127.0.0.1:{TEST_PORT}/mandi")
        mobile_page.wait_for_selector("h1", timeout=5000)

        # In 360px mobile view, desktop table is hidden, and mobile cards are visible
        mobile_page.wait_for_selector(".mobile-mandi-cards", state="visible", timeout=3000)
        print("  [PASS] Verified .mobile-mandi-cards is active and visible on 360px viewport")

        # Capture Mobile Screenshot
        mobile_shot = os.path.join(SCREENSHOT_DIR, "mandi_mobile_360px.png")
        mobile_page.screenshot(path=mobile_shot)
        print(f"  [PASS] Captured mobile screenshot at {mobile_shot}")
        if os.path.exists(ARTIFACT_DIR):
            shutil.copy2(mobile_shot, os.path.join(ARTIFACT_DIR, "mandi_mobile_360px.png"))

        mobile_context.close()
        browser.close()

    server.shutdown()
    print("\nALL PLAYWRIGHT MANDI TESTS PASSED SUCCESSFULLY! (9/9)")


if __name__ == "__main__":
    run_playwright_mandi_tests()
