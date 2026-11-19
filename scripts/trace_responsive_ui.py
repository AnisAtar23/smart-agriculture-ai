import asyncio
import json
import os
from pathlib import Path
from playwright.async_api import async_playwright

CHROME_PATH = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
OUTPUT_DIR = Path(r"docs\fix\screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_FILE = Path(r"docs\fix\trace_ui_data.json")

VIEWPORTS = [
    {"name": "360px", "width": 360, "height": 740, "is_mobile": True},
    {"name": "390px", "width": 390, "height": 844, "is_mobile": True},
    {"name": "768px", "width": 768, "height": 1024, "is_mobile": False},
    {"name": "1024px", "width": 1024, "height": 768, "is_mobile": False},
    {"name": "1366px", "width": 1366, "height": 768, "is_mobile": False},
    {"name": "1920px", "width": 1920, "height": 1080, "is_mobile": False},
]

ROUTES = [
    {"name": "home", "url": "http://localhost:5173/"},
    {"name": "diagnosis", "url": "http://localhost:5173/diagnosis"},
    {"name": "mandi", "url": "http://localhost:5173/mandi"},
    {"name": "coverage", "url": "http://localhost:5173/coverage"},
    {"name": "marketplace", "url": "http://localhost:5173/marketplace"},
    {"name": "knowledge", "url": "http://localhost:5173/knowledge"},
    {"name": "experts", "url": "http://localhost:5173/experts"},
    {"name": "about", "url": "http://localhost:5173/about"},
    {"name": "recommendations", "url": "http://localhost:5173/recommendations"},
    {"name": "risk", "url": "http://localhost:5173/risk"},
]

AUDIT_JS = """
(() => {
    // 1. Horizontal Overflow
    const scrollW = document.documentElement.scrollWidth;
    const clientW = document.documentElement.clientWidth;
    const innerW = window.innerWidth;
    const hasHorizontalOverflow = scrollW > innerW + 1;
    const overflowDiff = Math.max(0, scrollW - innerW);

    // 2. Kisan AI Button Overlap
    const kisanBtn = document.querySelector('button[style*="fixed"]') || Array.from(document.querySelectorAll('button')).find(b => b.innerText.includes('Kisan AI'));
    let kisanAudit = null;
    if (kisanBtn) {
        const kbRect = kisanBtn.getBoundingClientRect();
        const interactive = Array.from(document.querySelectorAll('button, a, input, select, textarea, table, [role="button"], .card, .pagination'));
        const overlaps = [];
        for (const el of interactive) {
            if (el === kisanBtn || kisanBtn.contains(el)) continue;
            const r = el.getBoundingClientRect();
            if (r.width > 0 && r.height > 0) {
                const isOverlapping = !(r.right < kbRect.left || r.left > kbRect.right || r.bottom < kbRect.top || r.top > kbRect.bottom);
                if (isOverlapping) {
                    overlaps.push({
                        tag: el.tagName,
                        className: (el.className || '').toString().slice(0, 40),
                        text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 35),
                        rect: { top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right) }
                    });
                }
            }
        }
        kisanAudit = {
            found: true,
            rect: { top: Math.round(kbRect.top), bottom: Math.round(kbRect.bottom), left: Math.round(kbRect.left), right: Math.round(kbRect.right), width: Math.round(kbRect.width), height: Math.round(kbRect.height) },
            overlapsCount: overlaps.length,
            overlaps: overlaps.slice(0, 10)
        };
    } else {
        kisanAudit = { found: false, overlapsCount: 0, overlaps: [] };
    }

    // 3. Tap targets under 44x44px
    const tapTargets = Array.from(document.querySelectorAll('button, a, input, select, textarea, [role="button"]'));
    const smallTargets = [];
    for (const el of tapTargets) {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.height > 0) {
            if (r.width < 44 || r.height < 44) {
                smallTargets.push({
                    tag: el.tagName,
                    text: (el.innerText || el.getAttribute('aria-label') || el.value || '').trim().slice(0, 30),
                    width: Math.round(r.width),
                    height: Math.round(r.height)
                });
            }
        }
    }

    // 4. Clipped Text (where scrollWidth > clientWidth)
    const textEls = Array.from(document.querySelectorAll('h1, h2, h3, h4, p, span, th, td, label'));
    const clipped = [];
    for (const el of textEls) {
        if (el.children.length === 0 && el.innerText && el.innerText.trim().length > 0) {
            if (el.scrollWidth > el.clientWidth + 2) {
                clipped.push({
                    tag: el.tagName,
                    text: el.innerText.trim().slice(0, 40),
                    scrollWidth: Math.round(el.scrollWidth),
                    clientWidth: Math.round(el.clientWidth)
                });
            }
        }
    }

    return {
        horizontalOverflow: {
            hasOverflow: hasHorizontalOverflow,
            scrollWidth: scrollW,
            innerWidth: innerW,
            diff: overflowDiff
        },
        kisanBtn: kisanAudit,
        smallTapTargetsCount: smallTargets.length,
        smallTapTargetsSample: smallTargets.slice(0, 8),
        clippedTextCount: clipped.length,
        clippedTextSample: clipped.slice(0, 8)
    };
})()
"""

async def run_ui_audit():
    results = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME_PATH, headless=True)
        
        for vp in VIEWPORTS:
            vp_name = vp["name"]
            results[vp_name] = {}
            print(f"=== Auditing Viewport: {vp_name} ({vp['width']}x{vp['height']}) ===")
            
            context = await browser.new_context(
                viewport={"width": vp["width"], "height": vp["height"]},
                is_mobile=vp.get("is_mobile", False),
                device_scale_factor=2 if vp.get("is_mobile") else 1
            )
            page = await context.new_page()

            for route in ROUTES:
                route_name = route["name"]
                url = route["url"]
                try:
                    await page.goto(url, wait_until="networkidle", timeout=15000)
                    await page.wait_for_timeout(800)
                    
                    # Capture screenshot
                    shot_path = OUTPUT_DIR / f"{route_name}_{vp_name}.png"
                    await page.screenshot(path=str(shot_path), full_page=False)

                    # Run audit evaluation
                    audit_res = await page.evaluate(AUDIT_JS)
                    audit_res["screenshot"] = str(shot_path)
                    results[vp_name][route_name] = audit_res

                    ov = "OVERFLOW!" if audit_res["horizontalOverflow"]["hasOverflow"] else "ok"
                    kb_ov = f"{audit_res['kisanBtn']['overlapsCount']} overlaps" if audit_res["kisanBtn"]["found"] else "no btn"
                    print(f"  [{route_name}] {ov} (+{audit_res['horizontalOverflow']['diff']}px) | Kisan AI: {kb_ov} | Small Targets: {audit_res['smallTapTargetsCount']}")

                except Exception as e:
                    print(f"  [{route_name}] ERROR: {e}")
                    results[vp_name][route_name] = {"error": str(e)}

            # Special case: Diagnosis Results Page state
            try:
                print(f"  [diagnosis_results_active] Triggering sample diagnosis result at {vp_name}...")
                await page.goto("http://localhost:5173/diagnosis", wait_until="networkidle", timeout=15000)
                await page.wait_for_timeout(1000)
                
                # Click a sample leaf card (e.g. Tomato Leaf or sample buttons)
                sample_clicked = False
                for btn_text in ["Tomato Leaf", "Sample Leaf", "Cotton Leaf", "Try Sample"]:
                    btn = page.get_by_text(btn_text, exact=False)
                    if await btn.count() > 0:
                        await btn.first.click()
                        sample_clicked = True
                        break
                
                if sample_clicked:
                    await page.wait_for_timeout(3500) # Wait for diagnosis pipeline to return
                    shot_path = OUTPUT_DIR / f"diagnosis_result_active_{vp_name}.png"
                    await page.screenshot(path=str(shot_path), full_page=False)
                    audit_res = await page.evaluate(AUDIT_JS)
                    audit_res["screenshot"] = str(shot_path)
                    results[vp_name]["diagnosis_results_active"] = audit_res
                    print(f"  [diagnosis_results_active] Captured. Kisan AI overlaps: {audit_res['kisanBtn']['overlapsCount']}")
            except Exception as e:
                print(f"  [diagnosis_results_active] ERROR: {e}")

            await context.close()

        await browser.close()

    # Save summary json
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nAudit complete. Data written to {DATA_FILE}")

if __name__ == "__main__":
    asyncio.run(run_ui_audit())
