# Scalable Source-Grounded Treatment Knowledge Engine: Official Source Inventory & Licenses (Phase T0)

> **Document Status**: Phase T0 Baseline Inventory & License Verification  
> **Git Branch**: `treatment-kb`  
> **Storage Policy**: Raw binary files reside strictly **outside** the Git repository (`C:\Users\anisa\Documents\Plant Dataset\treatment_sources\`). Only cryptographic hashes (SHA-256), schemas, and verified metadata are committed to Git.  
> **Prerequisite Status**: Safety Fixes **F1–F5 verified and passing** (Banned chemical blocklist, preference type-spoofing prevention, allow-list registry enforcement, dosage clamping, and source grounding verification).

---

## 1. Non-Negotiable Architectural Principles

1. **Zero Agronomy from LLM Memory**: Every symptom, control measure, cultural practice, active ingredient, dose, application interval, and economic threshold level (ETL) must trace directly to a verified source document, specific page number, and short quote ($\le 25$ words). An LLM may only extract, paraphrase, or translate retrieved passages; it is prohibited from inventing treatments.
2. **Chemical Synthetic Doses Exclusively from CIB&RC**: All synthetic chemical recommendations must match official Central Insecticides Board & Registration Committee (CIB&RC) *"Major Uses of Pesticides"* rows based on `crop + target_pest + active_ingredient + formulation`. University packages of practices (PoP) and IPM packages supply cultural, biological, and organic methods, but **never** chemical doses.
3. **Statutory Conflict Resolution**: If a university or extension publication recommends a chemical not found in CIB&RC major uses for that specific crop and pest, it is **never** recommended to the farmer; it is flagged in `docs/conflicts.md` for agronomic review.
4. **Dynamic Database Coverage**: The system must never claim universal coverage. Coverage statistics shown on UI dashboards must be computed live from database rows.

---

## 2. Evidence Tiers Framework

Every generated plan displays an empirical Evidence Tier badge computed deterministically by code from data provenance:

| Tier | Badge | Criteria & Data Governance |
| :---: | :--- | :--- |
| **Tier A** | **Reviewed** | Every item traces to a named source document, page, and quote; explicitly signed off and dated by a certified agronomist (`reviewed_by`, `reviewed_on`). |
| **Tier B** | **Source-Backed** | Every item traces to an official source document with quote and page number; agronomist review pending. Chemical doses strictly from CIB&RC rows. |
| **Tier C** | **General Guidance** | Broad integrated pest management (IPM) principles only (e.g. sanitation, crop rotation). Zero commercial product names or chemical dosages. |
| **Tier D** | **Not Covered** | Problem outside verified knowledge base. Zero treatment advice generated; displays differential diagnostic causes and escalates to *Expert Connect*. |

---

## 3. Verified Official Source Register

All raw source files are verified, cataloged, and stored outside the repository at `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\`.

### 3.1. CIB&RC Statutory Chemical & Biological Registries (PPQS / MoA&FW)

| Source ID | Official Title | Publisher & Portal | As-On Date | License / Terms of Use | File Size & Pages | SHA-256 Checksum |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| `CIBRC-MUP-INSECT-2026` | Major Uses of Pesticides (Insecticides) | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/MUP%20%28insecticide%29%20%2030.09.2026.pdf) | 30-Sep-2026 | Government Open Data License (GODL-India) / NDSAP | 1,735 KB<br>(108 pages) | `e0aaa0826d1134361ccba09ae649dbbda442ef8773c35af70e14282fe4d6ced1` |
| `CIBRC-MUP-FUNG-2026` | Major Uses of Pesticides (Fungicides) | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/Fungicide%20MUP%20%20as%20on%2030.09.2026.pdf) | 30-Sep-2026 | Government Open Data License (GODL-India) / NDSAP | 1,454 KB<br>(91 pages) | `e6a539cfd2657c8dec752827d4da777e16ab3f4915bbbc88abed9248018136f4` |
| `CIBRC-MUP-HERB-2026` | Major Uses of Pesticides (Herbicides) | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/4.%20Herbicides%20MUP%20as%20on%2030.09.2026.pdf) | 30-Sep-2026 | Government Open Data License (GODL-India) / NDSAP | 1,074 KB<br>(79 pages) | `ef5768101e7edaf7076a78fe9090d779e4b799df50fbb2ed13d1159bb53277ce` |
| `CIBRC-MUP-BIOFUNG-2026` | Major Uses of Pesticides (Bio-Fungicides) | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/3.%20bio%20fungicides%20MUP%20as%20on%2030.09.2026.pdf) | 30-Sep-2026 | Government Open Data License (GODL-India) / NDSAP | 333 KB<br>(20 pages) | `d684bb54569bcfeb66842f5fb0d1870fa488e473f1c08d9aca4f9e8b01c5939a` |
| `CIBRC-MUP-BIOINSECT-2026` | Major Uses of Pesticides (Bio-Insecticides) | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/MUP%20%28bio%20insecticide%29%2030.09.2026.pdf) | 30-Sep-2026 | Government Open Data License (GODL-India) / NDSAP | 485 KB<br>(19 pages) | `0d89307acdea8ea0b59f6e0451ec2c764aece9f1df828852b3a865225900713c` |
| `CIBRC-MUP-PGR-2026` | Major Uses of Pesticides (Plant Growth Regulators) | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/5.%20PGR%20MUP%20as%20on%2030.09.2026.pdf) | 30-Sep-2026 | Government Open Data License (GODL-India) / NDSAP | 403 KB<br>(14 pages) | `b446a6172eefc4325056791cd472d15dca4462ab45407194a95f70c56b090682` |
| `CIBRC-BANNED-RESTRICTED-2026` | List of Pesticides Banned, Refused Registration and Restricted in Use | CIB&RC, PPQS, GoI<br>[ppqs.gov.in](https://ppqs.gov.in/sites/default/files/list_of_pesticides_which_are_banned_refused_registration_and_restricted_in_use_0.pdf) | 30-Sep-2026 | Official Public Statutory Notice / Free distribution | 71 KB<br>(6 pages) | `5ebab38905e47555f4fdc60309ef180fc3745d413f4fbdb5ea5e7a790676c22b` |

---

### 3.2. NIPHM / DPPQS AESA-Based IPM Packages (Wave 1 Crops)

| Source ID | Crop | Official Document Title | Publisher & Direct Link | As-On Date | Pages | SHA-256 Checksum |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| `NIPHM-IPM-SOYBEAN` | **Soybean** | AESA Based IPM Package for Soybean | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../soyabean.pdf](https://ppqs.gov.in/sites/default/files/soyabean.pdf) | 2024 | 56 | `e9b86ca26849de28e8c56bed905129b181482f19c44f4c77341410bc96638c97` |
| `NIPHM-IPM-COTTON` | **Cotton** | AESA Based IPM Package for Cotton | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../cotton.pdf](https://ppqs.gov.in/sites/default/files/cotton.pdf) | 2024 | 94 | `9cde813fca5e1a8960b3d0597ee7aaee85ae013f21d5db624cf3f4689b20d5d2` |
| `NIPHM-IPM-PIGEONPEA` | **Pigeonpea** *(Tur)* | AESA Based IPM Package for Pigeonpea / Red Gram | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../red_gram.pdf](https://ppqs.gov.in/sites/default/files/red_gram.pdf) | 2024 | 52 | `6bb5dfe8568f599df1ce52866c19b2ec2c6653b9168cf52329210997da08509f` |
| `NIPHM-IPM-CHICKPEA` | **Chickpea** *(Chana)* | AESA Based IPM Package for Chickpea / Gram | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../chickpea.pdf](https://ppqs.gov.in/sites/default/files/chickpea.pdf) | 2024 | 56 | `f396c912b9e1c1971755b6058eb409f8eec1f9c4fe4f11b158044c14dbe88018` |
| `NIPHM-IPM-RICE` | **Rice** *(Paddy)* | AESA Based IPM Package for Rice | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../rice.pdf](https://ppqs.gov.in/sites/default/files/rice.pdf) | 2024 | 53 | `9d63c8d64e67ca08fc35a804df522f812e28ef479ebf9241eea42c20e6d7486f` |
| `NIPHM-IPM-TOMATO` | **Tomato** | AESA Based IPM Package for Tomato | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../tomato.pdf](https://ppqs.gov.in/sites/default/files/tomato.pdf) | 2024 | 64 | `86beb3a251bf405a20915e4e3660fc33468f9f6e1fc0090106914c6d63cfaf4b` |
| `NIPHM-IPM-SUGARCANE` | **Sugarcane** | AESA Based IPM Package for Sugarcane | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../sugarcane.pdf](https://ppqs.gov.in/sites/default/files/sugarcane.pdf) | 2024 | 66 | `0c1bfe634185444da43ff217c9910eed6dd1a5a356437f81cd16c0668a672609` |
| `NIPHM-IPM-CHILLI` | **Chilli** | AESA Based IPM Package for Chillies / Capsicum | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../chillies_capsicum.pdf](https://ppqs.gov.in/sites/default/files/chillies_capsicum.pdf) | 2024 | 60 | `42df1c402b992616fe78a45f5c32308693b8d4cd2126290f476a0c2587aa1524` |
| `NIPHM-IPM-ONION` | **Onion** | AESA Based IPM Package for Onion | NIPHM & DPPQS, MoA&FW<br>[ppqs.gov.in/.../onion.pdf](https://ppqs.gov.in/sites/default/files/onion.pdf) | 2024 | 60 | `c15f0e6c031315c5813b45d59daed225f53dd76f8b0bd6c7fbf0b9fbd08b49dc` |

---

### 3.3. Maharashtra Agricultural Universities Packages of Practices (PoP)

| Source ID | Institution | Scope & Document Title | Primary Language | License & Terms | Access Method |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `MPKV-POP-KHARIF-RABI` | Mahatma Phule Krishi Vidyapeeth, Rahuri | Krishi Dinadarshika & Package of Practices (Field & Vegetable Crops) | Marathi (`mr`) | Maharashtra Agricultural Universities Act, 1967 Extension Mandate | University publication counter / Extension portal (`mpkv.ac.in`) |
| `VNMKV-POP-MARATHWADA` | Vasantrao Naik Marathwada Krishi Vidyapeeth, Parbhani | Marathwada Kharif & Rabi Pik Sanrakshan Margadarshika | Marathi (`mr`) | Statutory State University Non-Commercial Extension Use | University extension portal (`vnmkv.ac.in`) |
| `PDKV-POP-VIDARBHA` | Dr. Panjabrao Deshmukh Krishi Vidyapeeth, Akola | Vidarbha Pik Sanrakshan va Vyavasthapan Pustika | Marathi (`mr`) | Statutory State University Non-Commercial Extension Use | University extension portal (`pdkv.ac.in`) |
| `BSKKV-POP-KONKAN` | Dr. Balasaheb Sawant Konkan Krishi Vidyapeeth, Dapoli | Konkan Krishi Tantradnyan va Pik Sanrakshan | Marathi (`mr`) | Statutory State University Non-Commercial Extension Use | University extension portal (`bskkv.ac.in`) |

---

### 3.4. Regional Agro-Climatic Contingency & Real-Time Surveillance

| Source ID | Agency | Scope & Document Title | Geographic Coverage | Official URL |
| :--- | :--- | :--- | :--- | :--- |
| `ICAR-CRIDA-MAHARASHTRA-36` | ICAR - Central Research Institute for Dryland Agriculture | District Agriculture Contingency Plans | All 36 Districts of Maharashtra | [crida.in/.../Maharashtra.html](http://www.crida.in/cp-2012/StatewisePlans/Maharashtra.html) |
| `NCIPM-CROPSAP-MAHARASHTRA` | ICAR - National Research Centre for Integrated Pest Management & Commissionerate of Agriculture, GoM | Crop Pest Surveillance and Advisory Project (CROPSAP) | Real-time taluka/district surveillance in Maharashtra | [cropsap.maharashtra.gov.in](http://cropsap.maharashtra.gov.in) |

---

## 4. Disallowed and Secondary Sources

To preserve strict scientific integrity, the following rules govern source qualification:

* **TNAU Agritech Portal**: Designated as **Secondary Only**. TNAU publishes valuable agricultural advice, but its recommendations apply to Tamil Nadu agro-climatic conditions (Cauvery basin, high sodicity, Southern peninsular rainfall). It is **never** permitted as a primary authority for Maharashtra crops.
* **Strictly Disallowed**:
  - Commercial retail / e-commerce agricultural websites (e.g. AgroStar, BigHaat, Amazon, KisanSeva commercial blogs).
  - Wikipedia, crowd-sourced wikis, and agronomy forums.
  - News articles, personal farmer blogs, or YouTube transcripts.
  - Ungrounded LLM training memory without passage retrieval.

---

## 5. License Terms & Legal Compliance

1. **Government Open Data License (GODL-India) / NDSAP**:
   - Covers official PPQS, CIB&RC, DAC&FW, and Ministry of Agriculture publications.
   - Authorizes worldwide, royalty-free, non-exclusive use, adaptation, and distribution, conditional upon clear source attribution.
2. **ICAR Open Access Data Use Licence**:
   - Governs research publications from ICAR institutions (CRIDA, NCIPM).
   - Permits academic, non-profit, educational, and extension use with institutional attribution.
   - Prohibits direct commercial resale of raw datasets without prior written authorization.
3. **Maharashtra State Agricultural Universities Mandate**:
   - Published under the statutory extension education mandate of the Maharashtra Agricultural Universities Act, 1967.
   - Free non-commercial distribution for farmer education and public extension.

