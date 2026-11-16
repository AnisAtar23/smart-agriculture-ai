from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto("http://localhost:5173", wait_until="networkidle")
    page.wait_for_timeout(1000)
    page.locator("text=Diagnose").first.click()
    page.wait_for_timeout(1500)
    
    # Query all images inside the sample crops grid
    imgs = page.locator("div.agri-card img").all()
    print("Found sample cards with images:", len(imgs))
    for i, img in enumerate(imgs):
        print(f"  [{i+1}] src={img.get_attribute('src')} | alt={img.get_attribute('alt')}")
        
    page.screenshot(path="C:/Users/anisa/.gemini/antigravity/brain/f38b037e-ef17-4c22-ad94-ae9ba3d6d278/scratch/verify_real_sample_images.png")
    print("Saved screenshot to scratch/verify_real_sample_images.png")
    browser.close()
