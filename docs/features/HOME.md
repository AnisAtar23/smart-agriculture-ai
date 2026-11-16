# Home Page Redesign Feature Documentation

## Overview
The Home page (`/`) of the Smart Agriculture AI Assistant has been redesigned from a monolithic legacy layout into a high-performance, mobile-first, 12-section experience tailored for smallholder farmers in Maharashtra.

- **Branch**: `feature-home`
- **Main Entry**: [`frontend/src/pages/Home/index.jsx`](file:///c:/Users/anisa/.gemini/antigravity-ide/scratch/smart-agriculture/frontend/src/pages/Home/index.jsx)
- **i18n Translation Matrix**: [`frontend/src/pages/Home/i18n/translations.js`](file:///c:/Users/anisa/.gemini/antigravity-ide/scratch/smart-agriculture/frontend/src/pages/Home/i18n/translations.js)
- **Local Dev URLs**:
  - Frontend: `http://localhost:5173/`
  - Backend API: `http://127.0.0.1:8000/`

---

## 12 Ordered Sections

| # | Section Name | Component | Key Highlights |
|---|---|---|---|
| 1 | **Hero** | `HeroSection.jsx` | Plain headline, primary "Scan a leaf" (camera) & secondary "Talk to Kisan AI" (mic), language switcher (English, Marathi, Hindi), live `CountUp` numbers (5 crops, 36 districts, 3 languages), phone-style `ScanFrame` with scanning beam and cycling example results. |
| 2 | **Quick Actions** | `QuickActionsSection.jsx` | 6 accessible cards (&ge;48px touch targets): Scan leaf, Weather advice, Mandi prices, Ask an expert, Knowledge, Shop. |
| 3 | **Live Strip** | `LiveStripSection.jsx` | Live weather & spray-window advice for saved district + today's top mandi prices with dates and `aria-live`. Resilient hiding when data is absent. |
| 4 | **How It Works** | `HowItWorksSection.jsx` | 4 sticky steps (Take a photo &rarr; Check crop &amp; problem &rarr; Add weather advice &rarr; Choose treatment) with visual filling indicator. |
| 5 | **Feature Bento Grid** | `FeatureBentoSection.jsx` | 6 interactive tiles covering Photo Check, Weather Spray Timing, Mandi Wholesale Rates, Treatment Choice, Expert Officers, and Marathi/Hindi speech. |
| 6 | **Crops We Cover** | `CoverageMarqueeSection.jsx` | Infinite smooth marquee with Tomato, Potato, Pepper, Sugarcane, Cotton, Soybean, and Rice; badges for "Supported" vs "Early support"; link to `/coverage`. |
| 7 | **Choose Your Way** | `ChooseYourWaySection.jsx` | 4 clear care pathways (Organic, Biological, Chemical, Integrated); explicit safety warning note to follow product labels. |
| 8 | **Safety Promise** | `SafetyPromiseSection.jsx` | 3 verified code-enforced commitments: Honest certainty (&lt;70% confidence recommends expert), Official government pesticide list only, Pre-harvest interval (PHI) waiting days. |
| 9 | **Try It Now** | `TryItNowSection.jsx` | Real field leaf photos (Tomato Early Blight, Potato Late Blight, Pepper Bacterial Spot, Sugarcane Red Rot, Soybean Cercospora) with instant demo diagnosis. |
| 10 | **Seasonal Tips** | `SeasonalTipsSection.jsx` | Real-time Rabi season university recommendations (MPKV Rahuri / VNMKV Parbhani) for Wheat, Chickpea, and Onion. |
| 11 | **FAQ** | `FaqSection.jsx` | 8 accessible accordion items with full keyboard support (`Enter`/`Space`) and `aria-expanded` attributes. |
| 12 | **Final CTA** | `FinalCtaSection.jsx` | Clean high-contrast closing card with direct links to leaf scan and voice chat. |

---

## Phase 2 QA & Verification Report

### 1. Viewports & Multilingual Rendering
Verified via automated Playwright test suite (`tests/test_playwright_home_qa.py`):
- **Mobile (360 x 800 px)**:
  - English H1: `SPOT CROP PROBLEMS EARLY. TREAT THEM THE SAFE WAY.`
  - Marathi H1: `पिकांवरील रोग वेळीच ओळखा. योग्य आणि सुरक्षित उपाय करा.`
  - Full-page screenshots saved: `home_mobile_360px_en.png`, `home_mobile_360px_mr.png`
- **Tablet (768 x 1024 px)**:
  - Full responsive layout verified: `home_tablet_768px_en.png`, `home_tablet_768px_mr.png`
- **Desktop (1280 x 800 px)**:
  - Full desktop layout verified: `home_desktop_1280px_en.png`, `home_desktop_1280px_mr.png`

### 2. Accessibility & Motion
- **Reduced Motion**: Verified with browser emulation `prefers-reduced-motion: reduce`. Scan animations suppress, CSS transitions bypass, and dual-track marquee stops animating to prevent motion sickness.
- **Keyboard Navigation**: Interactive elements receive clean focus rings with Tab key. FAQ accordion expands/collapses cleanly via `Enter` key (`aria-expanded="true"`).
- **Touch Targets**: All interactive elements exceed the minimum 44px (Quick action cards: 160px; buttons: 48px).

### 3. Plain Language & Banned Terms Audit
- Checked entire Home directory against `config/banned_ui_terms.json`.
- **Result: 0 banned terms detected**. All technical jargon (e.g. CIBRC, PoP, fallback) replaced with plain farmer-friendly terminology.

### 4. API Resilience & Offline Graceful Degradation
- Simulated 100% network failure by intercepting and aborting all requests to `/api/v1/risk`, `/api/v1/mandi`, and `/api/v1/weather`.
- **Result**: Zero React uncaught exceptions. The Home page loads stably, and the `LiveStripSection` cleanly hides itself without leaving blank or broken layout containers.

### 5. Empirical Performance & Bundle Size
- **DOM Ready Time**: 468 ms
- **Page Load Time**: 470 ms
- **First Contentful Paint (FCP)**: 1,008 ms (1.01s &mdash; target &lt; 2.5s)
- **Cumulative Layout Shift (CLS)**: 0.000 (target &lt; 0.1)
- **Asset Optimization**: Replaced legacy 1,087 KB uncompressed image (`hero_farmer.jpg`) with optimized 17 KB WebP samples, reducing initial image load weight by **98.4%**.
