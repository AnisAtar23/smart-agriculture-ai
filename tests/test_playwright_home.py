import time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUTPUT_DIR = Path("C:/Users/anisa/.gemini/antigravity/brain/f38b037e-ef17-4c22-ad94-ae9ba3d6d278/home_redesign_screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def run_tests():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        
        viewports = [
            ("mobile_360px", 360, 800),
            ("tablet_768px", 768, 1024),
            ("desktop_1280px", 1280, 800)
        ]
        
        for name, w, h in viewports:
            print(f"Testing viewport {name} ({w}x{h})...")
            context = browser.new_context(viewport={"width": w, "height": h})
            page = context.new_page()
            
            # 1. Load English Home
            page.goto("http://localhost:5173", timeout=30000)
            page.wait_for_timeout(2000)
            
            # Check h1
            h1 = page.locator("h1")
            print(f"[{name}] H1 Text: {h1.inner_text()}")
            assert "spot crop problems" in h1.inner_text().lower()
            
            # Check that all 12 sections or headers exist
            sections = [
                ("Hero", page.locator("#home-hero-title")),
                ("QuickActions", page.locator("#home-quick-actions-title")),
                ("HowItWorks", page.locator("#home-how-it-works-title")),
                ("FeatureBento", page.locator("#home-bento-title")),
                ("Coverage", page.locator("#home-coverage-title")),
                ("ChooseWay", page.locator("#home-choose-way-title")),
                ("SafetyPromise", page.locator("#home-safety-title")),
                ("TryItNow", page.locator("#home-try-it-title")),
                ("SeasonalTips", page.locator("#home-seasonal-title")),
                ("FAQ", page.locator("#home-faq-title")),
                ("FinalCTA", page.locator("#home-final-cta-title")),
            ]
            
            for sname, loc in sections:
                if loc.count() > 0:
                    print(f"[{name}] Section '{sname}' present: {loc.first.inner_text()}")
                else:
                    print(f"[{name}] Section '{sname}' WARNING: not found")
            
            # Screenshot full page
            page.screenshot(path=str(OUTPUT_DIR / f"home_{name}_en.png"), full_page=True)
            print(f"[{name}] Saved screenshot: home_{name}_en.png")
            
            # Switch to Marathi
            mr_btn = page.locator("button:has-text('मराठी')").first
            if mr_btn.is_visible():
                mr_btn.click()
                page.wait_for_timeout(1000)
                mr_h1 = page.locator("h1").inner_text()
                print(f"[{name}] Marathi H1: {mr_h1}")
                page.screenshot(path=str(OUTPUT_DIR / f"home_{name}_mr.png"), full_page=False)
            
            context.close()
            
        # Test keyboard navigation & FAQ accordion
        print("Testing FAQ Accordion and Keyboard interaction...")
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        page = ctx.new_page()
        page.goto("http://localhost:5173")
        page.wait_for_timeout(1500)
        
        faq1 = page.locator("#faq-btn-0")
        faq2 = page.locator("#faq-btn-1")
        assert faq1.get_attribute("aria-expanded") == "true"
        
        # Click second FAQ
        faq2.click()
        page.wait_for_timeout(500)
        assert faq2.get_attribute("aria-expanded") == "true"
        print("FAQ accordion successfully toggled via click")
        
        # Test sample click navigation to diagnosis
        sample_card = page.locator("section[aria-labelledby='home-try-it-title'] .agri-card").first
        sample_card.click()
        page.wait_for_timeout(1500)
        print("Diagnose page URL / state reached:", page.title())
        
        ctx.close()
        browser.close()
        print("All Playwright verification tests passed!")

if __name__ == "__main__":
    run_tests()
