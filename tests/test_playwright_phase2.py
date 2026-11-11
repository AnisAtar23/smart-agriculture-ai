import asyncio
import json
import re
from playwright.async_api import async_playwright

BANNED_PATH = "config/banned_ui_terms.json"
CHROME_PATH = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
SCREENSHOT_DIR = r"C:/Users/anisa/.gemini/antigravity/brain/f38b037e-ef17-4c22-ad94-ae9ba3d6d278"

with open(BANNED_PATH, "r", encoding="utf-8") as f:
    banned_data = json.load(f)

BANNED_TERMS = banned_data["banned_terms"]

ROUTES = [
    ("Home", "/"),
    ("Diagnose", "/diagnosis"),
    ("Mandi", "/mandi"),
    ("Coverage", "/coverage"),
    ("Marketplace", "/marketplace"),
    ("Knowledge", "/knowledge"),
    ("Experts", "/experts"),
    ("Recommendations", "/recommendations"),
    ("Risk", "/risk"),
    ("About", "/about"),
    ("Contact", "/contact"),
    ("Insights", "/insights"),
]

# Terms that may appear inside legal/scientific proper nouns only inside Credits/TechDetail (which shouldn't render on normal routes)
# Note: "Tomato Early Blight" is fine; we check banned terms with word boundaries.
def find_banned_in_text(text):
    hits = []
    for term in BANNED_TERMS:
        pattern = r"(?<![A-Za-z0-9_])" + re.escape(term) + r"(?![A-Za-z0-9_])"
        for m in re.finditer(pattern, text, re.IGNORECASE):
            # Grab context snippet
            start = max(0, m.start() - 30)
            end = min(len(text), m.end() + 30)
            hits.append((term, text[start:end].replace("\n", " ")))
    return hits

async def main():
    all_passed = True
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME_PATH, headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 850})
        page = await context.new_page()

        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        print("=== Phase 2 DOM & Plain Language Verification ===")
        for name, route in ROUTES:
            url = f"http://localhost:5173{route}"
            await page.goto(url, wait_until="networkidle")
            await page.wait_for_timeout(400)

            text = await page.inner_text("body")
            hits = find_banned_in_text(text)

            # Specifically check Mandi Resource ID / OGDL
            if name == "Mandi" and ("Resource ID:" in text or "9ef84268" in text):
                hits.append(("Resource ID", "Found Resource ID in Mandi farmer view"))

            if hits:
                all_passed = False
                print(f"[FAIL] {name} ({route}) -> {len(hits)} banned hits:")
                for term, ctx in hits[:5]:
                    print(f"   - [{term}]: ...{ctx}...")
            else:
                print(f"[PASS] {name} ({route}) -> 0 banned terms in farmer view")

            # Capture key screenshots
            if name in ["Home", "Mandi", "Contact", "Risk"]:
                await page.screenshot(path=f"{SCREENSHOT_DIR}/phase2_{name.lower()}.png")

        # Test interactive Diagnosis sample click + certainty bar + ?tech=1 check
        print("\n=== Testing Diagnosis Sample Result & ?tech=1 Toggle ===")
        await page.goto("http://localhost:5173/diagnosis", wait_until="networkidle")
        sample_card = page.get_by_text("Tomato Leaf", exact=True)
        if await sample_card.count() > 0:
            await sample_card.first.click()
            await page.wait_for_timeout(2400)
            diag_text = await page.inner_text("body")
            if "How sure we are:" in diag_text and "High" in diag_text:
                print("[PASS] Diagnosis shows 'How sure we are: High'")
            else:
                all_passed = False
                print("[FAIL] Diagnosis missing plain-language 'How sure we are'")

            diag_hits = find_banned_in_text(diag_text)
            if diag_hits:
                all_passed = False
                print(f"[FAIL] Diagnosis result has banned hits: {diag_hits}")
            else:
                print("[PASS] Diagnosis result has 0 banned terms in farmer view")

            await page.screenshot(path=f"{SCREENSHOT_DIR}/phase2_diagnosis_result.png")

            # Test ?tech=1 mode reveals TechDetail
            await page.goto("http://localhost:5173/diagnosis?tech=1", wait_until="networkidle")
            sample_card2 = page.get_by_text("Tomato Leaf", exact=True)
            if await sample_card2.count() > 0:
                await sample_card2.first.click()
                await page.wait_for_timeout(2400)
                tech_text = await page.inner_text("body")
                if "Technical details" in tech_text or "Model Architecture" in tech_text:
                    print("[PASS] ?tech=1 successfully reveals Technical details accordion")
                else:
                    all_passed = False
                    print("[FAIL] ?tech=1 did not show Technical details accordion")
        else:
            all_passed = False
            print("[FAIL] Could not locate Tomato Leaf sample card for auto-click")

        if console_errors:
            all_passed = False
            print(f"\n[FAIL] Console/Page errors: {console_errors}")
        else:
            print("\n[PASS] Zero JS page errors across all 12 routes")

        await browser.close()

    if not all_passed:
        raise SystemExit(1)

asyncio.run(main())
