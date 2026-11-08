"""
Audit script for User-Facing UI Plain Language.
Scans all frontend files and backend user-facing text for technical terms,
classifies each string, and generates docs/ui_text/AUDIT.csv.
"""

import os
import re
import csv
import json
from pathlib import Path

# 1. Load Banned Terms Configuration
CONFIG_PATH = Path("config/banned_ui_terms.json")
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    banned_cfg = json.load(f)

BANNED_TERMS = [t.lower() for t in banned_cfg["banned_terms"]]
REPLACEMENTS = banned_cfg.get("replacements", {})

# Exact terms regex pattern with word boundaries where applicable
pattern_terms = [re.escape(t) for t in banned_cfg["banned_terms"]]
BANNED_REGEX = re.compile(r"\b(" + "|".join(pattern_terms) + r")\b", re.IGNORECASE)

# Additional technical jargon indicators
TECH_PATTERNS = [
    re.compile(r"\b(accuracy|f1-score|recall|precision|epoch|batch_size|backbone|classifier head)\b", re.IGNORECASE),
    re.compile(r"\b(http|api/|post|get|json|schema|endpoint|dataset_images|measured_accuracy)\b", re.IGNORECASE),
    re.compile(r"\b\d+(\.\d+)?%\s*(accuracy|certainty|confidence)\b", re.IGNORECASE),
    re.compile(r"\b(clinical certainty|certainty threshold|foliar pathology)\b", re.IGNORECASE),
    re.compile(r"\b(stage\s*[0-2]|dual-stage|tri-tier)\b", re.IGNORECASE),
]

# Must-stay safety and compliance indicators
SAFETY_PATTERNS = [
    re.compile(r"\b(safe|safety|danger|toxic|warning|precaution|protective|gloves|mask|gear|ppe)\b", re.IGNORECASE),
    re.compile(r"\b(waiting period|harvest|phi|interval|days before harvest)\b", re.IGNORECASE),
    re.compile(r"\b(expert|consult|agronomist|check with an expert|extension officer)\b", re.IGNORECASE),
    re.compile(r"\b(sure|confidence|high|medium|low|certainty|unverified|unsupported|not sure)\b", re.IGNORECASE),
    re.compile(r"\b(simulated|estimated|demo|sample|label|follow the label)\b", re.IGNORECASE),
]

def check_banned(text: str) -> list:
    """Returns list of banned terms found in text."""
    found = []
    text_lower = text.lower()
    for term in BANNED_TERMS:
        if term in text_lower:
            found.append(term)
    return found

def classify_string(text: str, file_path: str = ""):
    """Classifies a user-facing string into technical, must-stay, or fine, and determines risk."""
    banned_hits = check_banned(text)
    is_tech = bool(banned_hits)
    for p in TECH_PATTERNS:
        if p.search(text):
            is_tech = True
            break

    is_safety = False
    for p in SAFETY_PATTERNS:
        if p.search(text):
            is_safety = True
            break

    # Determine category
    if is_safety and is_tech:
        category = "must-stay"
        risk = "high"
        why = f"Mixes critical safety/certainty message with technical terms: {', '.join(banned_hits) if banned_hits else 'internal metrics'}"
    elif is_safety:
        category = "must-stay"
        risk = "medium" if "percent" in text or "%" in text else "low"
        why = "Safety warning, uncertainty notice, expert consultation advice, or demo badge"
    elif is_tech:
        category = "technical"
        if any(h in ["zero synthetic chemical dosages issued per safety protocol", "unsupported ai suggestion", "resnet", "gemini", "groq", "whisper", "dual-stage", "pipeline"] for h in banned_hits):
            risk = "high"
        elif any(h in ["cib&rc", "cibrc", "package of practices", "pop", "bharat gap", "nasa power", "open-meteo"] for h in banned_hits):
            risk = "medium"
        else:
            risk = "medium"
        why = f"Contains technical model/framework/system jargon: {', '.join(banned_hits) if banned_hits else 'technical metric'}"
    else:
        category = "fine"
        risk = "low"
        why = "Clean farmer-friendly UI text"

    return category, risk, why, banned_hits

def propose_plain_text(text: str, category: str, banned_hits: list) -> str:
    """Generates plain language rewrite for technical and mixed must-stay strings."""
    if category == "fine":
        return text

    proposed = text

    # Specific common replacements
    substitutions = [
        (r"Dual-stage deep learning vision diagnostics, microclimate risk forecasting, and evidence-grounded treatment plans for sustainable, high-yield farming\.",
         "Helping farmers spot crop problems early, check local weather, and choose safe treatments for healthy crops."),
        (r"AI Crop Disease Diagnosis, NASA POWER Environmental Outbreak Prediction, Evidence-Ranked Guidance, Verified Agri Marketplace, and Expert Consultation\.",
         "Smart crop care, weather-based outbreak forecasts, safe university treatment advice, and direct expert help."),
        (r"Verified against ICAR Package of Practices, CIB&RC Chemical Registry & Bharat GAP standards",
         "Advice follows agricultural university guidance and approved government lists."),
        (r"Apply CIB&RC approved Mancozeb 75% WP @ 2.5g/L water or Copper Oxychloride 50% WP @ 3g/L\. Observe strict 7-day PHI\.",
         "Apply government-approved copper spray as per label directions. Wait at least 7 days before harvest."),
        (r"Apply Trichoderma viride @ 5g/L water or Neem Seed Kernel Extract \(NSKE 5%\)\. Ensure zero synthetic pesticides are applied\.",
         "Apply natural neem extract or bio-fungicide spray. No synthetic chemicals are needed for this condition."),
        (r"Zero synthetic chemical dosages issued per safety protocol",
         "For safety, no chemical doses are shown for this result."),
        (r"UNSUPPORTED AI SUGGESTION",
         "Advice not verified"),
        (r"Diagnostic confidence is below 65% clinical certainty threshold\.",
         "We are not sure about this diagnosis. Please check with an agricultural expert."),
        (r"Current vision model currently supports Pepper, Potato, and Tomato\. For other crops, results are unverified — consult an expert\.",
         "Currently supports Pepper, Potato, and Tomato. For other crops, please consult an agricultural expert."),
        (r"Our AI diagnostic pipeline and agronomic engines are assessing your crop leaf\.",
         "Our assistant is checking your photo and reviewing crop advice."),
        (r"आमचे AI निदान मॉडेल आणि कृषी तज्ज्ञ प्रणाली तुमच्या पिकाच्या पानांची तपासणी करत आहेत\.",
         "आमची प्रणाली तुमच्या पिकाच्या पानांचा फोटो तपासून सल्ला तयार करत आहे."),
        (r"हमारा AI डायग्नोस्टिक पाइपलाइन और कृषि विशेषज्ञ सिस्टम आपकी पत्ती की जांच कर रहा है।",
         "हमारा सहायक आपके पत्ते की फोटो देखकर सलाह तैयार कर रहा है।"),
        (r"Connecting to diagnostic engine\. Live stage progress will appear once verified\.",
         "Connecting to diagnosis service. Step-by-step progress will appear shortly."),
        (r"Treatment advice synthesized from ICAR Package of Practices\.",
         "Treatment advice prepared from agricultural university guidance."),
        (r"ICAR guidelines synthesized",
         "University guidance checked"),
        (r"Microclimate assessed",
         "Local weather checked"),
        (r"Live matrix of supported deep learning diagnostic heads, beta multi-crop models, and upcoming roadmap crops\.",
         "See which crops are supported today, which are in early testing, and what is coming next."),
        (r"Calibrated heads • \$\\ge\$96% accuracy \(ECE <3\.5%\)",
         "Full Support • High certainty"),
        (r"Did our model misidentify your leaf or crop\? Report the true label here\. Submissions are queued for human agronomist review and are never automatically retrained into active models\.",
         "Did we get your crop or problem wrong? Tell us the correct name here. An agricultural expert will review it."),
        (r"CIB&RC Registered Chemical Interventions for",
         "Government-approved chemical treatments for"),
        (r"CIB&RC Pollinator Safety Rule: Never spray systemic or contact chemicals during peak morning bee foraging hours \(8:00 AM – 11:00 AM\) to protect flower pollination and fruit setting\.",
         "Bee Safety Rule: Do not spray chemicals in the morning (8:00 AM to 11:00 AM) when honeybees are pollinating flowers."),
        (r"Certified Bharat GAP & ICAR Schedule",
         "Approved Agricultural Guidance"),
        (r"Official ICAR & Bharat GAP Advice",
         "Official University & Safety Advice"),
        (r"Observe strict 7-14 day Pre-Harvest Intervals \(PHI\) before final harvest per Bharat GAP\.",
         "Wait at least 7 to 14 days after spraying before harvesting crops, as stated on the product label."),
        (r"Zero Synthetic Fungicide Required",
         "No chemical spray needed"),
        (r"Prohibited on healthy tissue to preserve natural phyllosphere microbiome and avoid unnecessary chemical costs\.",
         "Do not spray chemicals on healthy leaves. This protects good microbes and saves money."),
        (r"Targeted CIB&RC Chemical Spray",
         "Approved chemical spray if needed"),
        (r"CIB&RC certified multi-site protectant",
         "Government-approved protective fungicide"),
        (r"Research Team & Academic Credentials \(Tech Coders\)",
         "Project Team & Student Developers (Tech Coders)"),
        (r"Team Lead & Full-Stack / ML Integration",
         "Project Lead & Software Developer"),
        (r"Data Analytics & Model Benchmarking",
         "Data & Agricultural Analysis"),
        (r"UI/UX & Mobile Experience Designer",
         "User Experience & Mobile Design"),
        (r"Frontend Architecture & Components",
         "Website Interface Developer"),
        (r"Human-in-the-Loop Expert Fallback",
         "Help from Agricultural Experts"),
        (r"Dual-stage CNN pathogen classification & YOLO lesion localization with automatic confidence gating\.",
         "Smart plant disease detection and leaf damage analysis with expert verification."),
        (r"Bharat GAP Standards: Export Quality & Residue Safety",
         "Safe Farming Practices: Crop Quality & Residue Safety"),
        (r"Bharat GAP Standards",
         "Safe Farming Practices"),
        (r"CIB&RC Pollinator Safety Rule:",
         "Bee Safety Rule:"),
        (r"Unverified Option - Source Not Found in Retrieved PoP Passages",
         "Advice Not Verified - Could not verify with agricultural university guidance"),
        (r"ICAR / Maharashtra Agricultural Universities Package of Practices",
         "Maharashtra Agricultural University Guidance"),
        (r"Wear PPE and observe PHI\.",
         "Wear protective clothing and observe the waiting period before harvest."),
        (r"CIB&RC Reg:",
         "Official Approval No:"),
        (r"CIB&RC Major Uses of Pesticides",
         "Government-approved pesticide schedule"),
        (r"All recommendations adhere to Indian Council of Agricultural Research \(ICAR\) Package of Practices and CIB&RC statutory regulations\.",
         "Advice follows agricultural university guidance and approved government lists."),
        (r"Uploaded image was identified as a non-plant object, background clutter, or non-agricultural subject\.",
         "The photo does not look like a crop leaf. Please take a clear photo of the plant leaf."),
        (r"The uploaded photo does not appear to be agricultural foliage or plant material\.",
         "The photo does not show a crop leaf. Please take a clear photo in good light."),
        (r"ICAR & Maharashtra SAU Package of Practices \(PoP\)",
         "Agricultural university guidance"),
        (r"ICAR Vegetable Package of Practices",
         "Agricultural university guidance"),
        (r"CIB&RC Registered Fungicide Schedule",
         "Government-approved fungicide schedule"),
        (r"CIB&RC Registered Bio-pesticides Standard",
         "Approved bio-pesticides guidance"),
        (r"CIB&RC Registered Bio-pesticides",
         "Government-approved bio-pesticides"),
        (r"CIB&RC Registered Schedule",
         "Government-approved schedule"),
        (r"Bharat GAP Standard Guidelines",
         "Good agricultural practices"),
        (r"Bharat GAP Standard",
         "Good agricultural practices"),
        (r"ICAR Package of Practices",
         "Agricultural university guidance"),
        (r"SAFETY CLAMPED: High dose of [^\]]+ to prevent crop phytotoxicity",
         "Adjusted to standard safe application rate to protect crops"),
    ]

    for pattern, repl in substitutions:
        if re.search(pattern, proposed, re.IGNORECASE):
            proposed = re.sub(pattern, repl, proposed, flags=re.IGNORECASE)

    # General replacements for remaining terms
    general_terms = [
        (r"\bGemini Multimodal Vision AI\b", "our AI"),
        (r"\bResNet-50 Calibrated\b", "our AI"),
        (r"\bOffline CNN\b", "our AI"),
        (r"\bResNet-50\b", "our AI"),
        (r"\bMobileNetV3\b", "our AI"),
        (r"\bCNN\b", "our AI"),
        (r"\bYOLO\b", "our AI"),
        (r"\bGemini\b", "our AI"),
        (r"\bGroq\b", "our assistant"),
        (r"\bWhisper\b", "voice assistant"),
        (r"\bNASA POWER\b", "weather forecast"),
        (r"\bOpen-Meteo\b", "weather forecast"),
        (r"\bPackage of Practices\b", "agricultural university guidance"),
        (r"\bPoP\b", "university guidance"),
        (r"\bCIB&RC\b", "government-approved pesticide list"),
        (r"\bCIBRC\b", "government-approved pesticide list"),
        (r"\bBharat GAP\b", "safe farming practices"),
        (r"\bPre-Harvest Interval \(PHI\)\b", "waiting period before harvest"),
        (r"\bPHI\b", "waiting period"),
    ]
    for pattern, repl in general_terms:
        proposed = re.sub(pattern, repl, proposed, flags=re.IGNORECASE)

    return proposed.strip()

def scan_files():
    """Scans all UI files and returns list of audited items."""
    entries = []

    # 1. frontend/index.html
    html_path = "frontend/index.html"
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        for idx, line in enumerate(lines, 1):
            line_str = line.strip()
            # Title
            m_title = re.search(r"<title>(.*?)</title>", line_str)
            if m_title:
                text = m_title.group(1).strip()
                cat, risk, why, banned = classify_string(text, html_path)
                plain = propose_plain_text(text, cat, banned)
                entries.append({
                    "file_line": f"{html_path}:{idx}",
                    "language": "en",
                    "current_text": text,
                    "category": cat,
                    "proposed_plain_text": plain,
                    "risk": risk,
                    "why": why,
                    "banned": banned
                })
            # Meta description
            m_meta = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', line_str)
            if m_meta:
                text = m_meta.group(1).strip()
                cat, risk, why, banned = classify_string(text, html_path)
                plain = propose_plain_text(text, cat, banned)
                entries.append({
                    "file_line": f"{html_path}:{idx}",
                    "language": "en",
                    "current_text": text,
                    "category": cat,
                    "proposed_plain_text": plain,
                    "risk": risk,
                    "why": why,
                    "banned": banned
                })

    # 2. Frontend React JSX & JS files
    frontend_src = Path("frontend/src")
    for file_p in sorted(frontend_src.rglob("*")):
        if not file_p.is_file() or file_p.suffix not in [".jsx", ".js"]:
            continue
        rel_path = file_p.as_posix()

        with open(file_p, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

        # Check for inline dictionaries (e.g. DiagnosisThinkingModal TRANSLATIONS)
        if file_p.name == "DiagnosisThinkingModal.jsx":
            in_marathi = False
            in_hindi = False
            for idx, line in enumerate(lines, 1):
                if "Marathi: {" in line: in_marathi = True; in_hindi = False; continue
                if "Hindi: {" in line: in_hindi = True; in_marathi = False; continue
                if in_marathi or in_hindi:
                    m = re.search(r"(\w+):\s*['\"]([^'\"]+)['\"]", line)
                    if m:
                        key_name, text = m.group(1), m.group(2)
                        lang = "mr" if in_marathi else "hi"
                        cat, risk, why, banned = classify_string(text, rel_path)
                        plain = propose_plain_text(text, cat, banned)
                        entries.append({
                            "file_line": f"{rel_path}:{idx} ({lang}.{key_name})",
                            "language": lang,
                            "current_text": text,
                            "category": cat,
                            "proposed_plain_text": plain,
                            "risk": risk,
                            "why": why,
                            "banned": banned
                        })
                    if "}," in line:
                        in_marathi = False
                        in_hindi = False

        for idx, line in enumerate(lines, 1):
            line_str = line.strip()

            # Skip imports, comments, console logs
            if line_str.startswith(("//", "/*", "*", "import ", "from ", "console.")):
                continue

            # JSX Text elements: >Text<
            jsx_texts = re.findall(r">([^<>{}\n\r]+)<", line)
            for t in jsx_texts:
                clean_t = t.strip()
                if len(clean_t) > 1 and not re.match(r"^[\s\d.,;:\-—–•()\[\]{}]+$", clean_t):
                    cat, risk, why, banned = classify_string(clean_t, rel_path)
                    plain = propose_plain_text(clean_t, cat, banned)
                    entries.append({
                        "file_line": f"{rel_path}:{idx}",
                        "language": "en",
                        "current_text": clean_t,
                        "category": cat,
                        "proposed_plain_text": plain,
                        "risk": risk,
                        "why": why,
                        "banned": banned
                    })

            # User-facing attributes: placeholder, title, alt, aria-label, aria-description
            attrs = re.findall(r'(placeholder|title|alt|aria-label|aria-description)=["\']([^"\']+)["\']', line)
            for attr_name, attr_val in attrs:
                clean_val = attr_val.strip()
                if len(clean_val) > 1:
                    cat, risk, why, banned = classify_string(clean_val, rel_path)
                    plain = propose_plain_text(clean_val, cat, banned)
                    entries.append({
                        "file_line": f"{rel_path}:{idx} [{attr_name}]",
                        "language": "en",
                        "current_text": clean_val,
                        "category": cat,
                        "proposed_plain_text": plain,
                        "risk": risk,
                        "why": why,
                        "banned": banned
                    })

            # Toast messages: showToast("...")
            toasts = re.findall(r'showToast\(["\']([^"\']+)["\']', line)
            for toast_val in toasts:
                clean_t = toast_val.strip()
                cat, risk, why, banned = classify_string(clean_t, rel_path)
                plain = propose_plain_text(clean_t, cat, banned)
                entries.append({
                    "file_line": f"{rel_path}:{idx} [toast]",
                    "language": "en",
                    "current_text": clean_t,
                    "category": cat,
                    "proposed_plain_text": plain,
                    "risk": risk,
                    "why": why,
                    "banned": banned
                })

            # User-facing object properties (title, desc, source, dosage, etc.)
            obj_props = re.findall(r'(title|desc|description|label|source|dosage|precautions|benefits|timing|heading|subheading|details|message|warning|caution|helpText|reason|direct_answer)\s*:\s*["\']([^"\']{2,})["\']', line)
            for prop_name, prop_val in obj_props:
                clean_val = prop_val.strip()
                # Skip code keys, internal ids, or class names
                if clean_val.startswith(("#", "var(--", "http", "/", "btn-", "grid-", "flex-")) or clean_val in ["active", "done", "pending", "failed", "skipped", "error", "success", "warning"]:
                    continue
                if len(clean_val) > 1 and not re.match(r"^[\s\d.,;:\-—–•()\[\]{}]+$", clean_val):
                    cat, risk, why, banned = classify_string(clean_val, rel_path)
                    plain = propose_plain_text(clean_val, cat, banned)
                    entries.append({
                        "file_line": f"{rel_path}:{idx} [{prop_name}]",
                        "language": "en",
                        "current_text": clean_val,
                        "category": cat,
                        "proposed_plain_text": plain,
                        "risk": risk,
                        "why": why,
                        "banned": banned
                    })

    # 3. Backend user-facing strings in app/services and app/api
    backend_targets = [
        "backend/app/services/diagnosis_service.py",
        "backend/app/services/ai_treatment_service.py",
        "backend/app/services/diagnosis_jobs_service.py",
        "backend/app/services/chat_service.py",
        "backend/app/services/recommendation_service.py",
        "backend/app/services/crop_health_service.py",
        "backend/app/services/rag_knowledge_service.py",
        "backend/app/services/treatment_knowledge_engine.py",
        "backend/app/services/region_service.py",
        "backend/app/api/routes/diagnosis.py",
        "backend/app/api/routes/treatment.py",
        "backend/app/api/routes/mandi.py",
        "backend/app/api/routes/chatbot.py",
        "backend/app/api/routes/voice.py",
    ]

    for bpath in backend_targets:
        if not os.path.exists(bpath):
            continue
        with open(bpath, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        for idx, line in enumerate(lines, 1):
            line_str = line.strip()
            # Match user-facing keys: direct_answer, message, disclaimer, stage_details, source, clamped, safety
            if any(k in line_str for k in ["direct_answer", "disclaimer", "disclaimers", "message", "details =", "stage_callback", "clamped =", "source_citation", "safety_instructions", "review_reason", "treatment_safety"]):
                # Extract string literals
                str_matches = re.findall(r'["\']([^"\']{10,})["\']', line_str)
                for s in str_matches:
                    if any(ig in s.lower() for ig in ["select ", "insert ", "create table", "%s", "{}", "debug", "logger.", "utf-8", "content-type", "application/json", "exception", "traceback"]):
                        continue
                    cat, risk, why, banned = classify_string(s, bpath)
                    plain = propose_plain_text(s, cat, banned)
                    entries.append({
                        "file_line": f"{bpath}:{idx}",
                        "language": "en",
                        "current_text": s,
                        "category": cat,
                        "proposed_plain_text": plain,
                        "risk": risk,
                        "why": why,
                        "banned": banned
                    })

    # De-duplicate identical file:line entries
    unique_entries = []
    seen = set()
    for e in entries:
        sig = (e["file_line"], e["current_text"])
        if sig not in seen:
            seen.add(sig)
            unique_entries.append(e)

    return unique_entries

def main():
    entries = scan_files()
    out_csv = Path("docs/ui_text/AUDIT.csv")
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["file:line or key", "language", "current text", "category", "proposed plain text", "risk", "why"])
        for e in entries:
            writer.writerow([
                e["file_line"],
                e["language"],
                e["current_text"],
                e["category"],
                e["proposed_plain_text"],
                e["risk"],
                e["why"]
            ])

    print(f"Generated {out_csv} with {len(entries)} total strings audited.")

    # Summary Statistics
    counts_by_cat = {"technical": 0, "must-stay": 0, "fine": 0}
    counts_by_risk = {"high": 0, "medium": 0, "low": 0}
    mixed_safety_tech = []
    backend_changes = []

    for e in entries:
        counts_by_cat[e["category"]] = counts_by_cat.get(e["category"], 0) + 1
        counts_by_risk[e["risk"]] = counts_by_risk.get(e["risk"], 0) + 1

        # Mixed safety + technical
        if e["category"] == "must-stay" and e["banned"]:
            mixed_safety_tech.append(e)

        # Backend items
        if "backend/" in e["file_line"]:
            if e["category"] in ["technical", "must-stay"] and e["current_text"] != e["proposed_plain_text"]:
                backend_changes.append(e)

    print("\n=== AUDIT SUMMARY COUNTS ===")
    print(f"Total User-Visible Strings: {len(entries)}")
    print(f"Category Breakdown:")
    print(f"  - Technical (Must Rewrite/Relocate): {counts_by_cat.get('technical', 0)}")
    print(f"  - Must-Stay (Safety/Certainty/Credits/Badges): {counts_by_cat.get('must-stay', 0)}")
    print(f"  - Fine (Plain farmer language): {counts_by_cat.get('fine', 0)}")
    print(f"Risk Breakdown:")
    print(f"  - High Risk: {counts_by_risk.get('high', 0)}")
    print(f"  - Medium Risk: {counts_by_risk.get('medium', 0)}")
    print(f"  - Low Risk: {counts_by_risk.get('low', 0)}")

    print(f"\nMixed Safety + Technical Strings: {len(mixed_safety_tech)}")
    print(f"Proposed Backend Text Changes: {len(backend_changes)}")

    # Dump JSON summaries for inspection
    with open("docs/ui_text/audit_summary.json", "w", encoding="utf-8") as f:
        json.dump({
            "total_strings": len(entries),
            "counts_by_category": counts_by_cat,
            "counts_by_risk": counts_by_risk,
            "mixed_safety_count": len(mixed_safety_tech),
            "backend_changes_count": len(backend_changes),
            "mixed_safety_tech_samples": mixed_safety_tech[:15],
            "backend_changes": backend_changes[:15]
        }, f, indent=2)

if __name__ == "__main__":
    main()
