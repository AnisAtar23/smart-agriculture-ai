# Field Photo-Collection Protocol: Maharashtra Crops

**Governed by**: Phase 1 Step 1.3 Specification  
**Standard**: Indian Council of Agricultural Research (ICAR) & State Agricultural Universities (SAUs: MPKV, PDKV, VNMKV, BSKKV)  
**Target Focus**: High-fidelity, zero-leakage field data collection for unrepresented crops (e.g., Turmeric, Jowar, Bajra, Tur/Arhar, Gram/Chickpea, Pomegranate, Onion).

---

## 1. Objectives & Scope

To train trustworthy machine-learning models that generalize to Indian smallholder conditions, field photos must capture natural environmental variance rather than artificial lab conditions. This protocol establishes strict guidelines for agricultural extension workers, farmers, and researchers when capturing diagnostic foliage photographs.

---

## 2. Sampling Requirements per Crop & Problem

| Parameter | Minimum Requirement | Recommended Target | Rationale |
| :--- | :--- | :--- | :--- |
| **Unique Plants Sampled** | $\ge 150$ distinct plants per disease/class | $\ge 500$ plants | Prevents leaf-level correlation leakage. |
| **Photos per Unique Plant** | Exactly 2 to 3 photos | 3 photos (Top, Underside, Context) | Captures adaxial and abaxial symptoms. |
| **Geographic Diversity** | $\ge 3$ different talukas / districts | $\ge 5$ districts across 2 zones | Avoids single-field soil/lighting bias. |
| **Growth Stages** | Vegetative, Flowering, and Fruit/Pod formation | All 3 growth stages | Disease symptoms evolve as foliage matures. |
| **Severity Spectrum** | Early (1–5%), Moderate (5–25%), Severe (>25%) | Uniform distribution across severities | Prevents models from learning only necrotic tissue. |
| **Healthy Control Leaves** | $\ge 200$ healthy leaves per crop | $\ge 500$ healthy leaves | Prevents false positives on natural leaf variegation. |

---

## 3. Photographic Acquisition Standards

### 3.1 Framing and Composition
1. **Primary Subject**: The symptomatic leaf or foliage cluster should occupy **60% to 80%** of the viewfinder.
2. **Angles**:
   - **Angle 1 (Adaxial - Upper Surface)**: Perpendicular ($90^\circ \pm 15^\circ$) to leaf plane.
   - **Angle 2 (Abaxial - Underside)**: Gently invert leaf to inspect pustules, sporulation, downy mildew, or spider mites.
   - **Angle 3 (Contextual Whole-Canopy)**: Semi-wide shot showing symptom distribution (lower leaves vs. apical canopy).
3. **Backgrounds**: Natural field backgrounds (soil, adjacent foliage, mulch, trellises, hands wearing clean agricultural gloves). **Do NOT place leaves on white paper, black cloth, or laboratory tables.**

### 3.2 Lighting and Environmental Conditions
- **Optimal Time**: Morning (8:00 AM – 11:30 AM) or Late Afternoon (3:30 PM – 5:30 PM) under diffused natural sunlight.
- **Direct Midday Glare**: Avoid harsh direct noon sunlight ($12:00\text{ PM} - 2:00\text{ PM}$) which causes white specular blowout and obscures chlorotic rings.
- **Moisture**: Document whether dew or recent rain is present. Excessive water droplets can reflect flash and mimic fungal spores.
- **Wind & Motion**: Hold leaf petiole gently or wait for wind gusts to subside to eliminate motion blur.

### 3.3 Hardware & Camera Specifications
- **Device**: Standard mobile phone camera ($\ge 8\text{ MP}$ sensor).
- **Focus**: Tap specifically on the lesion margin or infected area to ensure crisp edge acuity.
- **Flash**: Natural ambient light preferred; flash permitted ONLY in dense shadowed canopies.
- **Resolution**: Native capture $\ge 1080 \times 1080$ JPEG. Never use software beauty filters or HDR smoothing.

---

## 4. Metadata Logging & Chain of Custody

For every field upload or collection batch, the following metadata MUST be recorded:

1. **Unique Sample ID**: `<CropCode>_<District>_<YYYYMMDD>_<PlantSeq>` (e.g., `TUR_NANDED_20261025_0042`).
2. **Crop Name & Variety**: (e.g., Turmeric - *Salem* / *Prathiba*).
3. **GPS Coordinates & Altitude**: Geo-tag coordinates (lat, lon, elevation) to cross-reference with NASA POWER agro-meteorology.
4. **Agro-Climatic Zone**: Zones 1 through 9.
5. **Crop Age / Sowing Date**: Days after sowing (DAS).
6. **Recent Chemical Application**: Date and active ingredient of last fungicide/insecticide spray.

---

## 5. Agronomist Clinical Verification (Ground Truth Gate)

No image may enter the training or benchmark registry without certified clinical signoff:

```mermaid
flowchart TD
    A["Field Photo Captured"] --> B["Automated Quality Filter (Blur, Exposure, Part)"]
    B -->|"Pass"| C["Initial Extension Worker Label"]
    C --> D["Independent Review by University Agronomist (MPKV/PDKV/VNMKV/BSKKV/KVK)"]
    D --> E{"Diagnostic Certainty?"}
    E -->|"Confident (>=95%)"| F["Accepted to Tier-1 Ground Truth Registry"]
    E -->|"Ambiguous / Multiple Pathogens"| G["Microscopic / Lab Culture Confirmation"]
    E -->|"Unverifiable"| H["Discarded or Kept as Unverified Review Queue"]
```

- **Verification Standard**: Dual-agronomist agreement (Kappa inter-rater agreement $\kappa \ge 0.85$).
- **Multi-Infection Protocol**: When both fungal blight and aphid infestation coexist on one leaf, annotate primary foliar pathology and log co-infections in metadata.
