import asyncio
import json
from playwright.async_api import async_playwright
from trace_responsive_ui import AUDIT_JS, CHROME_PATH

async def check():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME_PATH, headless=True)
        c = await b.new_context(viewport={"width": 360, "height": 740}, is_mobile=True)
        pg = await c.new_page()
        await pg.goto("http://localhost:5173/", wait_until="load", timeout=15000)
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path="docs/fix/screenshots/home_360px.png")
        res = await pg.evaluate(AUDIT_JS)
        print("Home 360px overlaps:", res["kisanBtn"]["overlapsCount"])
        data = json.load(open("docs/fix/trace_ui_data.json"))
        data["360px"]["home"] = res
        with open("docs/fix/trace_ui_data.json", "w") as f:
            json.dump(data, f, indent=2)
        await b.close()

if __name__ == "__main__":
    import sys
    sys.path.append("scripts")
    asyncio.run(check())
