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
| 8 | **Safety Promise** | `SafetyPromiseSection.jsx` | 3 verified code-enforced commitments: Honest certainty (&lt;70% confidence recommends expert), Official CIBRC pesticide filter only, Pre-harvest interval (PHI) waiting days. |
| 9 | **Try It Now** | `TryItNowSection.jsx` | Real field leaf photos (Tomato Early Blight, Potato Late Blight, Pepper Bacterial Spot, Sugarcane Red Rot, Soybean Cercospora) with instant demo diagnosis. |
| 10 | **Seasonal Tips** | `SeasonalTipsSection.jsx` | Real-time Rabi season university recommendations (MPKV Rahuri / VNMKV Parbhani) for Wheat, Chickpea, and Onion. |
| 11 | **FAQ** | `FaqSection.jsx` | 8 accessible accordion items with full keyboard support (`Enter`/`Space`) and `aria-expanded` attributes. |
| 12 | **Final CTA** | `FinalCtaSection.jsx` | Clean high-contrast closing card with direct links to leaf scan and voice chat. |

---

## Performance & Optimization

- **Hero Image Optimization**: Replaced legacy uncompressed `hero_farmer.jpg` (1,087 KB) with lightweight WebP field leaf specimens (&lt;20 KB each) in [`frontend/public/samples/`](file:///c:/Users/anisa/.gemini/antigravity-ide/scratch/smart-agriculture/frontend/public/samples/).
- **Motion Runtime**: Packaged with `framer-motion` `LazyMotion` using `domAnimation`, saving ~45 KB compared to full bundle loading.
- **Accessibility**:
  - Touch targets minimum 48px across buttons and cards.
  - Strict Grade-6 plain farmer terminology (0 banned jargon terms, 0 exclamation marks).
  - Respects `prefers-reduced-motion: reduce`.
- **Verified Viewports**:
  - Mobile: 360 x 800 px (English & Marathi)
  - Tablet: 768 x 1024 px (English & Marathi)
  - Desktop: 1280 x 800 px (English & Marathi)
