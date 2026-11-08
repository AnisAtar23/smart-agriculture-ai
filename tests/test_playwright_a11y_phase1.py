import os
import sys
from playwright.sync_api import sync_playwright

def test_a11y_and_phase1_mechanisms():
    print("Running Playwright A11y & Phase 1 Mechanism Verification...")
    with sync_playwright() as p:
        chrome_path = r"C:\Users\anisa\AppData\Local\ms-playwright\chromium-1217\chrome-win64\chrome.exe"
        if os.path.exists(chrome_path):
            browser = p.chromium.launch(executable_path=chrome_path, headless=True)
        else:
            browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})

        # 1. Test Experts Page Heading Hierarchy & Rating Color
        print("Checking Experts Page heading hierarchy...")
        page.goto("http://localhost:5173/experts")
        page.wait_for_selector("h1")

        h1_text = page.locator("h1").first.inner_text()
        print(f"  Found H1: {h1_text}")
        assert "Connect with Agricultural Experts" in h1_text, f"Unexpected H1: {h1_text}"

        # Verify h2 exists before h3
        h2_locator = page.locator("h2")
        assert h2_locator.count() > 0, "No H2 found on Experts page! Heading level skipped."
        h2_text = h2_locator.first.inner_text()
        print(f"  Found H2: {h2_text}")
        assert "Available" in h2_text, f"Unexpected H2: {h2_text}"

        # Verify expert name is h3
        h3_count = page.locator("h3").count()
        print(f"  Found {h3_count} H3 elements for expert cards.")
        assert h3_count > 0, "No H3 found for expert cards!"

        # Verify Chat Now button has aria-label
        chat_btn = page.locator("button:has-text('CHAT NOW')").first
        aria_label = chat_btn.get_attribute("aria-label")
        print(f"  Chat button aria-label: {aria_label}")
        assert aria_label and "Chat now with" in aria_label, f"Missing or invalid aria-label: {aria_label}"

        # 2. Test Credits Modal
        print("\nChecking Credits Modal in Footer...")
        page.goto("http://localhost:5173/")
        page.wait_for_selector("footer")

        credits_btn = page.locator("footer button:has-text('Credits & Data Sources')")
        assert credits_btn.count() > 0, "Credits button not found in footer"
        credits_btn.click()

        # Modal should be open
        page.wait_for_selector("div[role='dialog']")
        credits_title = page.locator("#credits-title").inner_text()
        print(f"  Credits Dialog Opened: {credits_title}")
        assert "Credits, Licences & Data Attributions" in credits_title

        # Check for key dataset & statutory citations
        modal_text = page.locator("div[role='dialog']").inner_text()
        assert "Open-Meteo" in modal_text, "Missing Open-Meteo in Credits"
        assert "PlantVillage" in modal_text, "Missing PlantVillage in Credits"
        assert "CIB&RC" in modal_text, "Missing CIB&RC in Credits"
        print("  Verified Open-Meteo, PlantVillage, and CIB&RC citations in Credits modal.")

        # Test Esc key closes modal
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        assert page.locator("div[role='dialog']").count() == 0, "Credits modal did not close on Escape"
        print("  Credits modal closed successfully on Escape.")

        # 3. Test Technical Details Flag (?tech=1) and /technical Page
        print("\nChecking Technical Details Mode (?tech=1)...")
        page.goto("http://localhost:5173/?tech=1")
        page.wait_for_selector("footer")

        tech_link = page.locator("footer button:has-text('System Architecture & Models (Tech Mode)')")
        assert tech_link.count() > 0, "Technical link not visible in footer when ?tech=1"
        tech_link.click()

        page.wait_for_selector("h1:has-text('System Architecture & Empirical Benchmarks')")
        tech_h1 = page.locator("h1").inner_text()
        print(f"  Technical Page Opened: {tech_h1}")
        assert "System Architecture & Empirical Benchmarks" in tech_h1

        tech_body = page.locator("main").inner_text()
        assert "MobileNetV3-Large" in tech_body, "Missing MobileNetV3 in Technical Page"
        assert "ResNet-50" in tech_body, "Missing ResNet-50 in Technical Page"
        assert "99.59%" in tech_body, "Missing 99.59% accuracy in Technical Page"
        print("  Verified MobileNetV3-Large, ResNet-50, and 99.59% accuracy in Technical Page.")

        # 4. Test Computed Color Contrast for WCAG AA
        print("\nChecking Computed Color Contrast Ratios (WCAG AA >= 4.5:1)...")
        page.goto("http://localhost:5173/experts")
        contrast_results = page.evaluate("""() => {
            function getLuminance(r, g, b) {
                const a = [r, g, b].map(v => {
                    v /= 255;
                    return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
                });
                return a[0] * 0.2126 + a[1] * 0.7152 + a[2] * 0.0722;
            }
            function getContrast(rgb1, rgb2) {
                const l1 = getLuminance(...rgb1);
                const l2 = getLuminance(...rgb2);
                return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
            }
            function parseRgb(str) {
                const m = str.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
                return m ? [parseInt(m[1]), parseInt(m[2]), parseInt(m[3])] : [0,0,0];
            }

            // Muted text (experience)
            const mutedEl = document.querySelector('.agri-card div[style*=\"text-muted\"]') || document.querySelector('.agri-card div:nth-child(3)');
            const mutedColor = window.getComputedStyle(mutedEl).color;
            const mutedRatio = getContrast(parseRgb(mutedColor), [255, 255, 255]);

            // Rating text
            const ratingEl = document.querySelector('.agri-card span[style*=\"font-weight: 800\"]');
            const ratingColor = window.getComputedStyle(ratingEl).color;
            const ratingRatio = getContrast(parseRgb(ratingColor), [255, 255, 255]);

            // Footer subheadings
            const footerEl = document.querySelector('footer div[style*=\"letter-spacing\"]');
            const footerColor = window.getComputedStyle(footerEl).color;
            const footerBg = [13, 56, 35]; // --color-forest: #0d3823
            const footerRatio = getContrast(parseRgb(footerColor), footerBg);

            return {
                muted: { color: mutedColor, ratio: mutedRatio },
                rating: { color: ratingColor, ratio: ratingRatio },
                footer: { color: footerColor, ratio: footerRatio }
            };
        }""")

        print(f"  Muted text: {contrast_results['muted']['color']} -> Ratio: {contrast_results['muted']['ratio']:.2f}:1 (Requirement >= 4.5:1)")
        assert contrast_results['muted']['ratio'] >= 4.5, f"Muted text failed WCAG AA: {contrast_results['muted']['ratio']}"

        print(f"  Rating text: {contrast_results['rating']['color']} -> Ratio: {contrast_results['rating']['ratio']:.2f}:1 (Requirement >= 4.5:1)")
        assert contrast_results['rating']['ratio'] >= 4.5, f"Rating text failed WCAG AA: {contrast_results['rating']['ratio']}"

        print(f"  Footer subheadings: {contrast_results['footer']['color']} -> Ratio: {contrast_results['footer']['ratio']:.2f}:1 (Requirement >= 4.5:1)")
        assert contrast_results['footer']['ratio'] >= 4.5, f"Footer header failed WCAG AA: {contrast_results['footer']['ratio']}"

        browser.close()
        print("\nALL PLAYWRIGHT TESTS PASSED EMPIRICALLY!")

if __name__ == "__main__":
    test_a11y_and_phase1_mechanisms()
