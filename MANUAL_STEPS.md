# Manual Steps for Source Acquisition & Extension Verification

This document catalogs official sources that require manual downloading, portal navigation, or physical university counter procurement due to dynamic server sessions, state firewalls, or physical print formats.

---

## 1. Maharashtra State Agricultural Universities (SAUs) Packages of Practices

While national CIB&RC registers and NIPHM IPM packages have been automatically fetched and hashed to `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\`, state university publications are often released seasonally as physical booklets or require portal navigation.

### 1.1. MPKV Rahuri (Mahatma Phule Krishi Vidyapeeth)
* **Target Document**: *Krishi Dinadarshika (कृषी दिनदर्शिका) & Kharif-Rabi Pik Lagvad Tantradnyan (पीक लागवड तंत्रज्ञान)*
* **Official Portal**: [https://mpkv.ac.in](https://mpkv.ac.in)
* **Step-by-Step Acquisition**:
  1. Open [https://mpkv.ac.in](https://mpkv.ac.in) in your browser.
  2. Navigate to **Extension Education** $\rightarrow$ **Publications** $\rightarrow$ **Krishi Dinadarshika / Packages of Practices**.
  3. If digital PDF is active, download the latest Kharif/Rabi agricultural diary to:
     `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\mpkv_pop_field_crops.pdf`
  4. Physical copies can also be obtained from any Krishi Vigyan Kendra (KVK) in Western Maharashtra (e.g. Pune, Ahmednagar, Kolhapur, Solapur, Nashik).

### 1.2. VNMKV Parbhani (Marathwada Agricultural University)
* **Target Document**: *Pik Sanrakshan Margadarshika (पीक संरक्षण मार्गदर्शिका - खरीप व रब्बी)*
* **Official Portal**: [https://vnmkv.ac.in](https://vnmkv.ac.in)
* **Step-by-Step Acquisition**:
  1. Visit [https://vnmkv.ac.in](https://vnmkv.ac.in).
  2. Go to **Directorate of Extension Education** $\rightarrow$ **Farmer Corner / Pustika**.
  3. Download the Marathwada regional pest management guidelines and place at:
     `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\vnmkv_pop_marathwada.pdf`

### 1.3. Dr. PDKV Akola (Vidarbha Agricultural University)
* **Target Document**: *Pik Sanrakshan va Vyavasthapan Pustika (पीक संरक्षण व व्यवस्थापन)*
* **Official Portal**: [https://pdkv.ac.in](https://pdkv.ac.in)
* **Step-by-Step Acquisition**:
  1. Visit [https://pdkv.ac.in](https://pdkv.ac.in).
  2. Navigate to **Extension** $\rightarrow$ **Krishi Prakashane**.
  3. Download the Vidarbha agronomy and pest management booklet to:
     `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\pdkv_pop_vidarbha.pdf`

### 1.4. Dr. BSKKV Dapoli (Konkan Agricultural University)
* **Target Document**: *Konkan Krishi Tantradnyan (कोकण कृषी तंत्रज्ञान)*
* **Official Portal**: [https://bskkv.ac.in](https://bskkv.ac.in)
* **Step-by-Step Acquisition**:
  1. Visit [https://bskkv.ac.in](https://bskkv.ac.in).
  2. Navigate to **Extension** $\rightarrow$ **Publications**.
  3. Save the coastal horticulture and high-rainfall rice package to:
     `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\bskkv_pop_konkan.pdf`

---

## 2. ICAR-CRIDA District Contingency Plans (Maharashtra 36 Districts)

* **Target Documents**: 36 District Agriculture Contingency Plans
* **Official Portal**: [http://www.crida.in/cp-2012/StatewisePlans/Maharashtra.html](http://www.crida.in/cp-2012/StatewisePlans/Maharashtra.html)
* **Step-by-Step Acquisition**:
  1. Open [http://www.crida.in/cp-2012/StatewisePlans/Maharashtra.html](http://www.crida.in/cp-2012/StatewisePlans/Maharashtra.html).
  2. The table lists all 36 Maharashtra districts (Ahmednagar, Akola, Amravati, Aurangabad/Chhatrapati Sambhajinagar, Beed, Bhandara, Buldhana, Chandrapur, Dhule, Gadchiroli, Gondia, Hingoli, Jalgaon, Jalna, Kolhapur, Latur, Mumbai, Nagpur, Nanded, Nandurbar, Nashik, Osmanabad/Dharashiv, Palghar, Parbhani, Pune, Raigad, Ratnagiri, Sangli, Satara, Sindhudurg, Solapur, Thane, Wardha, Washim, Yavatmal).
  3. For each district of interest, click the district name to open the PDF plan and save to:
     `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\crida_<district>.pdf`

---

## 3. Post-Download Validation Script

Once you add any manual PDF to `C:\Users\anisa\Documents\Plant Dataset\treatment_sources\`, run the following command to automatically compute its cryptographic SHA-256 hash and append it to `data/source_registry.yaml`:

```powershell
python -c "
import os, hashlib
p = r'C:\Users\anisa\Documents\Plant Dataset\treatment_sources\<filename>.pdf'
if os.path.exists(p):
    with open(p, 'rb') as f:
        print('SHA-256:', hashlib.sha256(f.read()).hexdigest())
"
```
