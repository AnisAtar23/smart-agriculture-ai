import asyncio
import os
import subprocess
import time
from pathlib import Path
import shutil
from playwright.async_api import async_playwright

CHROME_PATH = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
OUTPUT_DIR = Path("docs/fix/screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR = Path(r"C:\Users\anisa\.gemini\antigravity\brain\f38b037e-ef17-4c22-ad94-ae9ba3d6d278")

VIEWPORTS = [
    ("360px", {"width": 360, "height": 740, "is_mobile": True}),
    ("768px", {"width": 768, "height": 1024, "is_mobile": False}),
    ("1366px", {"width": 1366, "height": 768, "is_mobile": False}),
]

async def main():
    # 1. Start backend uvicorn
    backend_env = os.environ.copy()
    backend_env["PYTHONPATH"] = "backend"
    backend_proc = subprocess.Popen(
        ["python", "-m", "uvicorn", "app.main:app", "--port", "8000"],
        env=backend_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 2. Start frontend vite
    frontend_proc = subprocess.Popen(
        ["npm", "--prefix", "frontend", "run", "dev", "--", "--port", "5173"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=True,
    )

    print("Waiting for servers to initialize...")
    time.sleep(4)

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(executable_path=CHROME_PATH, headless=True)

            for vp_name, vp_config in VIEWPORTS:
                print(f"Capturing Mandi page at {vp_name}...")
                context = await browser.new_context(viewport={"width": vp_config["width"], "height": vp_config["height"]})
                page = await context.new_page()

                # Navigate to Mandi page
                await page.goto("http://localhost:5173/mandi", wait_until="networkidle", timeout=15000)
                await page.wait_for_timeout(1000)

                # Capture full Mandi page
                out_path = OUTPUT_DIR / f"mandi_post_fix_{vp_name}.png"
                await page.screenshot(path=str(out_path), full_page=False)
                print(f"Saved: {out_path}")

                # Copy to artifact dir for display
                art_path = ARTIFACT_DIR / f"mandi_post_fix_{vp_name}.png"
                shutil.copy2(out_path, art_path)
                print(f"Copied to artifact dir: {art_path}")

                await context.close()

            await browser.close()
            print("All 3 viewports captured successfully!")

    finally:
        # Terminate servers
        print("Stopping dev servers...")
        try:
            backend_proc.terminate()
            backend_proc.wait(timeout=3)
        except Exception:
            backend_proc.kill()

        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(frontend_proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
        print("Dev servers stopped.")

if __name__ == "__main__":
    asyncio.run(main())
