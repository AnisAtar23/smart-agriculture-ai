import asyncio
import os
from pathlib import Path
from playwright.async_api import async_playwright

CHROME_PATH = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
OUTPUT_DIR = Path(r"C:\Users\anisa\.gemini\antigravity\brain\f38b037e-ef17-4c22-ad94-ae9ba3d6d278\phase4_screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

VIEWPORTS = [
    ("desktop_1280px", {"width": 1280, "height": 900}),
    ("mobile_360px", {"width": 360, "height": 740, "is_mobile": True}),
]

PAGES = [
    ("home", "http://localhost:5173/"),
    ("diagnose", "http://localhost:5173/diagnosis"),
    ("treatment", "http://localhost:5173/recommendations"),
    ("mandi", "http://localhost:5173/mandi"),
    ("coverage", "http://localhost:5173/coverage"),
    ("about", "http://localhost:5173/about"),
    ("marketplace", "http://localhost:5173/marketplace"),
]

async def capture_all():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME_PATH, headless=True)

        for vp_name, vp_config in VIEWPORTS:
            context = await browser.new_context(viewport={"width": vp_config["width"], "height": vp_config["height"]})
            page = await context.new_page()

            for page_name, url in PAGES:
                print(f"Capturing {page_name} at {vp_name}...")
                await page.goto(url, wait_until="networkidle")
                await page.wait_for_timeout(500)

                # Capture top/overview
                filepath = OUTPUT_DIR / f"{page_name}_{vp_name}.png"
                await page.screenshot(path=str(filepath))

                # Capture footer specifically for Home
                if page_name == "home":
                    footer = page.locator("footer")
                    if await footer.count() > 0:
                        footer_path = OUTPUT_DIR / f"footer_{vp_name}.png"
                        await footer.screenshot(path=str(footer_path))

            # Special capture: Diagnose with Sample Result
            print(f"Capturing diagnosis_result at {vp_name}...")
            await page.goto("http://localhost:5173/diagnosis", wait_until="networkidle")
            sample_card = page.get_by_text("Tomato Leaf", exact=True)
            if await sample_card.count() > 0:
                await sample_card.first.click()
                await page.wait_for_timeout(2500)
                res_path = OUTPUT_DIR / f"diagnosis_result_{vp_name}.png"
                await page.screenshot(path=str(res_path))

            # Special capture for desktop: Credits modal & Technical Page
            if vp_name == "desktop_1280px":
                # Open Credits modal from Home
                await page.goto("http://localhost:5173/", wait_until="networkidle")
                credits_btn = page.get_by_text("Credits & Data Sources", exact=True)
                if await credits_btn.count() > 0:
                    await credits_btn.first.click()
                    await page.wait_for_timeout(600)
                    credits_path = OUTPUT_DIR / "credits_modal_desktop.png"
                    await page.screenshot(path=str(credits_path))

                # Technical page
                await page.goto("http://localhost:5173/technical?tech=1", wait_until="networkidle")
                await page.wait_for_timeout(500)
                tech_path = OUTPUT_DIR / "technical_page_desktop.png"
                await page.screenshot(path=str(tech_path))

            await context.close()

        await browser.close()
    print(f"\nAll screenshots saved to {OUTPUT_DIR}")

if __name__ == "__main__":
    asyncio.run(capture_all())
