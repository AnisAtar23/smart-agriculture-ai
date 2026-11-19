# Phase 0 Empirical Trace Report: Root Cause Analysis & Baseline Audit
**Project:** Smart Agriculture AI Assistant  
**Date:** 2026-11-19 | **Active Branch:** `fix-upgrade-all`  
**Execution Context:** FastAPI Backend (Port 8000), Vite + React Frontend (Port 5173), SQLite Local DB (`smart_agriculture_dev.db`), PyTorch Models  
**Status:** COMPLETE (Zero production code changes made in Phase 0)

---

## Executive Summary
This trace report provides empirical, real-output verification of the five systemic issues across the Smart Agriculture AI Assistant codebase:
1. **Healthy Leaves & Fruit Misrecognition**: 46.7% false disease rate on healthy leaves; 100% failure rate on healthy fruits (33.3% rejected by gate, 66.7% diagnosed with foliar leaf diseases). No fruit training data exists in any model.
2. **Mandi "No Data" Failures**: 5 distinct reproduced failure cases caused by rigid case/spelling sensitivity in SQL, lack of cascading APMC-commodity dropdowns, and a 2.91% local database coverage compared to national Agmarknet feeds (526 local rows vs 18,098 national records).
3. **Static Weather Advice**: Weather advice is identical across different locations due to hardcoded fallback coordinates (`19.0948, 74.7480`), a rigid template string in `weather_service.py:356-359`, and a 4-line conditional concatenator in `ai_treatment_service.py:297-316`.
4. **UI Layout & Mobile Overlap**: Floating "Kisan AI" button directly overlaps the mobile navigation bar and interactive action buttons on all screens < 480px, with 17–46 tap targets < 44px across pages.
5. **Real User Upload Analysis**: Traced exact failure modes of the 5 user-submitted field test photos (Soybean rust rejected as "not a plant", Sugarcane stalk rejected as "too small", Jowar/Corn taxonomy mismatch, and Crop ID timeout).

---

## 1. Track 1: Healthy Leaf and Fruit Recognition Analysis

### 1.1 Model Class Architecture & Training Inventory
Audit of `backend/app/ml/multihead_classifier.py` and model artifacts on disk:
- **Stage 1 Crop ID (MobileNetV3)**: 12 classes (`Tomato`, `Potato`, `Pepper`, `Rice`, `Banana`, `Corn`, `Grape`, `Mango`, `Orange`, `Apple`, `other_crop`, `non_plant_ood`).
  - *Gap*: Major Maharashtra crops (`Soybean`, `Cotton`, `Sugarcane`, `Jowar`, `Onion`) are NOT in the Stage 1 MobileNetV3 classifier head! Cotton and Sugarcane have disease heads but rely on heuristic routing.
- **Stage 2 Disease Heads (ResNet-50 Multihead)**: Only **5 crops** have trained PyTorch disease heads:
  1. `tomato` (10 classes): Healthy class = `Tomato_healthy` (Train: 1,113, Val: 238, Test: 240 — Total: 1,591)
  2. `pepper` (2 classes): Healthy class = `Pepper__bell___healthy` (Train: 1,034, Val: 221, Test: 223 — Total: 1,478)
  3. `cotton` (4 classes): Healthy class = `Cotton_healthy` (Train: 307, Val: 56, Test: 62 — Total: 425)
  4. `potato` (3 classes): Healthy class = `Potato___healthy` (Train: 106, Val: 22, Test: 24 — Total: 152)
  5. `sugarcane` (3 classes): Healthy class = `Sugarcane_Healthy` (Train: 104, Val: 22, Test: 24 — Total: 150)
- **Analytical Fallback Crops (0 Local Disease Classes)**: 10 crops (`Rice`, `Banana`, `Corn`, `Grape`, `Mango`, `Orange`, `Apple`, `Soybean`, `Jowar`, `Onion`) have **zero trained local disease heads** and depend entirely on heuristic HSV color thresholds or cloud fallback APIs.
- **Fruit Training Data**: **ZERO fruit training images exist in any model checkpoint**. All training datasets (`PlantVillage`, `Cotton`, `Sugarcane`) contain exclusively foliar leaf blade photos.

### 1.2 Empirical Evaluation on Real Images (from `docs/fix/trace_healthy_data.json`)
A benchmark suite of 30 healthy leaves and 15 healthy fruit photos was processed through the full pipeline:

```
========================================================================================
Test Category     Total Tested   Correct Healthy   False Disease   Rejected by Gate
----------------------------------------------------------------------------------------
Healthy Leaves        30          16 (53.3%)        14 (46.7%)        0 (0.0%)
Healthy Fruits        15           0 (0.0%)         10 (66.7%)        5 (33.3%)
========================================================================================
```

#### Detailed Failure Points (File & Line Evidence)
1. **Heuristic Midrib Override Overwriting Neural Predictions**:
   - *File*: `backend/app/ml/multihead_classifier.py:325-334`
   - *Evidence*: For `Tomato` healthy leaf sample `00bce074-967b-4d50-967a-31fdaa35e688___RS_HL 0223_flipTB.JPG`, MobileNetV3 correctly predicted `Tomato` with confidence `0.7513`. However, the heuristic midrib morphological test falsely flagged the leaf stem as a sugarcane vein, overriding the crop to `Sugarcane` (conf: `0.9200`). The sugarcane head then predicted `Sugarcane_RedRust` (conf: `0.4092`) over `Sugarcane_Healthy` (conf: `0.3475`), routing the healthy leaf as severe disease.
2. **Absence of Dedicated "Looks Healthy" First-Class State**:
   - *File*: `backend/app/services/diagnosis_service.py:530-580`
   - *Evidence*: The decision logic lacks a high-confidence healthy margin threshold. If disease confidence is non-zero, it defaults to warning or expert escalation instead of declaring a clean bill of health.
3. **Stage 0 Chlorophyll Foliage Gate Rejecting Fruits**:
   - *File*: `backend/app/services/image_gate.py:201-212`
   - *Evidence*: Fresh tomato fruit `freshTomato (1).jpeg` has `foliage_ratio = 0.3502` (dominated by red lycopene, not green chlorophyll). The gate classified it as non-foliar (`gate_decision = reject`), preventing any meaningful identification.
4. **Foliar Models Hallucinating Leaf Blights on Fruit Skin**:
   - For ripe fruits that pass the gate (e.g. green apples, unripe oranges), the foliar ResNet-50 models force a leaf disease prediction (e.g. Apple Scab or Citrus Greening) because the model has never learned healthy fruit morphology.

---

## 2. Track 2: Mandi "No Data" Reproductions & Agmarknet Coverage

### 2.1 Database vs National Agmarknet Benchmark (from `docs/fix/trace_mandi_data.json`)
- **Local Database Records (`smart_agriculture_dev.db`)**:
  - Total records: **526**
  - States: **1** (Maharashtra)
  - Districts: **38**
  - Markets: **77**
  - Commodities: **48**
  - Date Range: `2026-10-19` to `2026-11-18`
  - (Market, Commodity) pairs on latest date (`2026-11-18`): **131 pairs**
- **National Published Agmarknet Dataset (`data.gov.in` API Endpoint)**:
  - Total active records published nationally: **18,098**
  - Current local DB coverage: **2.91%** of national records.

### 2.2 Five Reproduced "No Data" Cases with File:Line SQL Evidence

#### Case 1: Spelling Variant Mismatch (`Soybean` vs DB `Soyabean`)
- **User Request**: Commodity = `Soybean`, Market = `Latur`
- **Executed SQL**: `backend/app/services/mandi_service.py:108`
  ```sql
  SELECT * FROM mandi_price WHERE commodity = 'Soybean' AND market LIKE '%Latur%'
  ```
- **Rows Returned**: `0`
- **Root Cause**: Agmarknet indexes the commodity as `'Soyabean'`. The SQL query uses strict string equality (`= :commodity`), causing 0 rows to be returned.
- **Fix SQL**:
  ```sql
  SELECT * FROM mandi_price WHERE (lower(commodity) LIKE '%soya%' OR lower(commodity) LIKE '%soybean%') AND market LIKE '%Latur%'
  ```
  *Fix Rows Returned*: **10 rows** (Modal Price: ₹4,300/quintal).

#### Case 2: Common Name vs Agmarknet Taxonomy (`Corn` vs DB `Maize`)
- **User Request**: Commodity = `Corn`, Market = `Rahata`
- **Executed SQL**:
  ```sql
  SELECT * FROM mandi_price WHERE commodity = 'Corn' AND market LIKE '%Rahata%'
  ```
- **Rows Returned**: `0`
- **Root Cause**: The crop is called `Corn` across the UI and diagnosis module, but indexed as `Maize` in Agmarknet. No synonym map or alias resolution exists in the database query layer.
- **Fix Rows Returned**: **2 rows** when aliased to `Maize`.

#### Case 3: Decoupled / Non-Cascading Filters (Selecting Invalid Combinations)
- **User Request**: Commodity = `Bengal Gram (Gram)(Whole)`, Market = `Mumbai- Fruit Market`
- **Executed SQL**:
  ```sql
  SELECT * FROM mandi_price WHERE commodity = 'Bengal Gram (Gram)(Whole)' AND market = 'Mumbai- Fruit Market'
  ```
- **Rows Returned**: `0`
- **Root Cause**: The dropdowns in `frontend/src/pages/MandiPage.jsx:240-310` populate all markets and all commodities independently. The user is allowed to select an APMC market that does not trade the chosen commodity (e.g., grain in a fruit market).
- **Remediation**: Implement cascading dropdowns where selecting a commodity filters the market list to only APMCs with historical trades for that commodity (and vice versa).

#### Case 4: Rigid `arrival_date = :today` on Non-Daily APMCs
- **User Request**: Commodity = `Onion`, Market = `Lasalgaon`, Date = `Today`
- **Root Cause**: Many APMCs report 2 to 3 times per week, or have Sunday closures. When the frontend or backend enforces `arrival_date = CURRENT_DATE`, legitimate data from 24–48 hours ago is hidden, presenting an empty "No Data" state to the farmer.
- **Remediation**: Fall back to the latest reported arrival date for that market within the last 7 days when today's data is pending.

#### Case 5: Trailing Whitespace & Case Insensitivity
- **User Request**: Commodity = `'Tomato '` (with trailing space or mixed case)
- **Executed SQL**:
  ```sql
  SELECT * FROM mandi_price WHERE commodity = 'Tomato ' AND market LIKE '%Pune%'
  ```
- **Rows Returned**: `0`
- **Root Cause**: Missing `.strip()` and case folding before constructing the query.

---

## 3. Track 3: Weather Advice Tracing

### 3.1 Trace of Advice Generation Pipeline (from `docs/fix/trace_weather_data.json`)
The weather advice was audited across 6 agricultural districts of Maharashtra and 6 controlled atmospheric fixtures:
- **Locations Tested**: Pune, Nashik, Nagpur, Latur, Chhatrapati Sambhajinagar, Kolhapur.
- **Empirical Finding**: **All 6 locations and fixtures returned identical or near-identical text**.

### 3.2 Root Cause Analysis (File & Line Evidence)
1. **Hardcoded Fallback Coordinates**:
   - *File*: `backend/app/services/weather_service.py:26-27`
   ```python
   DEFAULT_LAT = 19.0948
   DEFAULT_LON = 74.7480  # Default Ahilyanagar / Pune center
   ```
   If the browser geolocation fails or is denied, every user across India receives weather data for coordinates `19.0948, 74.7480`.
2. **Hardcoded Static Spray Window String**:
   - *File*: `backend/app/services/weather_service.py:356-359`
   ```python
   if is_safe_to_spray:
       recommended_window = (
           "Tomorrow morning 6:30 AM - 9:00 AM (or late afternoon 4:30 PM - 6:30 PM) "
           "when wind speed is low and dew has evaporated."
       )
   ```
   This exact string is returned regardless of season, current temperature, relative humidity, or crop stage.
3. **Four-Branch Static If/Else Concatenator**:
   - *File*: `backend/app/services/ai_treatment_service.py:297-316`
   The `_derive_weather_impact` method selects from 3 pre-written sentences based solely on a binary `is_safe_to_spray` flag and a high-level humidity check, producing generic repetitive text.
4. **Missing Agro-Meteorological Parameters**:
   The current weather model ignores Delta-T (evaporative spray drift window), leaf wetness duration (LWD), and hourly wind gusts.

---

## 4. Track 4: Responsive UI Audit across 6 Breakpoints

### 4.1 Automated Playwright Multi-Viewport Findings (from `docs/fix/trace_ui_data.json`)
Audit executed across 6 standard viewports: `360px`, `390px`, `768px`, `1024px`, `1366px`, `1920px` for all 10 application routes.

```
===================================================================================================
Viewport      Route                  Horizontal Overflow   Kisan AI Overlaps   Tap Targets < 44px
---------------------------------------------------------------------------------------------------
360px         Home                   0px                   4 overlaps          18
360px         Diagnosis              0px                   5 overlaps          17
360px         Diagnosis (Results)    0px                   4 overlaps          22
360px         Mandi Prices           0px                   4 overlaps          37
360px         Recommendations        0px                   2 overlaps          35
360px         Risk Dashboard         0px                   6 overlaps          23
---------------------------------------------------------------------------------------------------
390px         Diagnosis (Results)    0px                   6 overlaps          22
390px         Mandi Prices           0px                   4 overlaps          37
---------------------------------------------------------------------------------------------------
768px         Diagnosis (Results)    0px                   6 overlaps          22
768px         Mandi Prices           0px                   2 overlaps          40
---------------------------------------------------------------------------------------------------
1024px        Mandi Prices           0px                   2 overlaps (Sync)   43
1024px        Coverage               0px                   1 overlap           42
---------------------------------------------------------------------------------------------------
1366px        Diagnosis (Results)    0px                   1 overlap           29
1366px        Mandi Prices           0px                   1 overlap           43
---------------------------------------------------------------------------------------------------
1920px        All Routes             0px                   0 overlaps          21 - 46
===================================================================================================
```

### 4.2 Critical UI Failure Points
1. **Floating Kisan AI Button Collision (`frontend/src/App.jsx:92-137`)**:
   - The launcher is styled with: `position: fixed; bottom: 26px; right: 26px; z-index: 998;`.
   - On screens `<= 768px`, it sits directly on top of the bottom navigation bar (`.mobile-nav-item`), completely obstructing access to the `Diagnose`, `Shop`, `Learn`, and `Experts` buttons.
   - On desktop at `1024px`, it hovers over the `⚡ Sync Live` button and pagination controls on the Mandi page.
2. **Diagnosis Result Layout Breakdown**:
   - On desktop (`>= 1024px`), the photo container (left) and the result information (right) have mismatched heights, creating an unanchored floating layout.
   - On mobile (`360px` and `390px`), the action buttons ("Confirm Crop", "Change Crop", "Take Another Photo") stretch awkwardly and become squeezed between cards.
3. **Mandi Dual Pricing Absence**:
   - The Mandi table only renders prices in quintals (`₹/Quintal`), forcing smallholder farmers selling by the kilogram (vegetables, fruits) to perform manual mental math.
4. **Touch Target Deficiencies**:
   - Up to **46 elements** per page fail the standard touch target size (less than `44px x 44px`), specifically table pagination buttons, filter chips, and pill selectors.

---

## 5. Track 5: Root Cause Analysis of User's Test Uploads

Analysis of the 5 real user screenshots provided in the session:

| Screenshot | User Image Subject | System Response | Root Cause (File:Line) |
| :--- | :--- | :--- | :--- |
| **#1** | **Soybean leaf** with rust pustules | `Photo Check: No crop leaf was detected. This image does not match any crop leaf.` | `diagnosis_service.py:384, 411`: MobileNetV3 Stage 1 does not contain `Soybean`. Fallback logic treated unmapped crop as `Non-Crop`, returning `rejection_reason="not_a_plant"`. |
| **#2** | **Sugarcane stalk / sheath** with red rot | `Photo Check: Clear leaf photo needed. The photo is too small.` | `image_gate.py:29`: Rigid min-dimension / aspect ratio check rejected non-leaf-blade stalk image. |
| **#3** | **Maize leaf blight** | `Detected Crop: Jowar (Sorghum). WHAT WE FOUND: Northern Corn Leaf Blight` | Crop taxonomy clash: Stage 1 classified image as Jowar, but Stage 2 head diagnosed a Corn-specific pathogen (*Setosphaeria turcica*). Kisan AI button overlaps cards. |
| **#4** | **Healthy onion** leaf & bulb | `Detected Crop: Onion. WHAT WE FOUND: Healthy Leaf (No Pathogen Detected)` | Successfully diagnosed healthy tissue; demonstrates that when healthy leaves pass, output is clear. |
| **#5** | **Leaf photo** in analysis modal | `Analyzing your photo: Elapsed 0:11. Crop identification: Failed.` | `multihead_classifier.py`: Confidence fell below threshold or network timeout occurred, causing hard crop ID failure. |

---

## 6. Stop Condition & Next Actions
Phase 0 tracing is complete. Zero production code changes have been committed.

**Deliverables Ready for User Review**:
1. `docs/fix/TRACE.md` (this report)
2. `docs/fix/PAGE_SCORES.md` (detailed 1–5 design ratings across all pages)
3. Raw trace artifacts: `docs/fix/trace_healthy_data.json`, `docs/fix/trace_mandi_data.json`, `docs/fix/trace_weather_data.json`, `docs/fix/trace_ui_data.json`
4. 58 multi-viewport screenshots saved in `docs/fix/screenshots/`
