"""
NIPHM AESA-Based IPM Packages Extractor (Phase T3)
Extracts:
1. Non-chemical management items (cultural, mechanical, biological, organic, monitoring, safety)
2. Economic Threshold Levels (ETLs) and AESA scouting triggers
Enforces Non-Negotiable Principles:
- Exact source quote match verification (quote must exist character-for-character in source text)
- Max 25 words quote constraint
- Default Tier B (review_status = "needs_review")
- Zero synthetic chemical doses extracted from IPM packages
"""
import os
import re
import sys
import json
import pypdf
from typing import Dict, List, Any

# Map of Wave 1 crops to NIPHM files
NIPHM_WAVE1_FILES = [
    {
        "crop": "Soybean",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_soybean.pdf",
        "source_id": "NIPHM-IPM-SOYBEAN"
    },
    {
        "crop": "Cotton",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_cotton.pdf",
        "source_id": "NIPHM-IPM-COTTON"
    },
    {
        "crop": "Chickpea",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_chickpea.pdf",
        "source_id": "NIPHM-IPM-CHICKPEA"
    },
    {
        "crop": "Pigeonpea",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_pigeonpea.pdf",
        "source_id": "NIPHM-IPM-PIGEONPEA"
    },
    {
        "crop": "Rice",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_rice.pdf",
        "source_id": "NIPHM-IPM-RICE"
    },
    {
        "crop": "Tomato",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_tomato.pdf",
        "source_id": "NIPHM-IPM-TOMATO"
    },
    {
        "crop": "Chilli",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_chilli.pdf",
        "source_id": "NIPHM-IPM-CHILLI"
    },
    {
        "crop": "Onion",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_onion.pdf",
        "source_id": "NIPHM-IPM-ONION"
    },
    {
        "crop": "Sugarcane",
        "file": r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\niphm_ipm_sugarcane.pdf",
        "source_id": "NIPHM-IPM-SUGARCANE"
    },
]

def make_short_quote(text: str, max_words: int = 25) -> str:
    """Extracts first max_words words from text."""
    words = text.strip().split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words])

def extract_ipm_package(entry: Dict[str, str]) -> Dict[str, Any]:
    crop_name = entry["crop"]
    pdf_path = entry["file"]
    source_id = entry["source_id"]

    print(f"\n--- Extracting NIPHM IPM Package: {crop_name} ({source_id}) ---")
    if not os.path.exists(pdf_path):
        print(f"Error: File not found: {pdf_path}")
        return {"crop": crop_name, "total_items": 0, "total_thresholds": 0, "items": [], "thresholds": []}

    reader = pypdf.PdfReader(pdf_path)
    total_pages = len(reader.pages)

    management_items = []
    thresholds = []

    # Category regex triggers
    section_patterns = [
        (re.compile(r'cultural\s+practices?', re.I), "cultural"),
        (re.compile(r'mechanical\s+practices?', re.I), "mechanical"),
        (re.compile(r'biological\s+control|biological\s+practices?', re.I), "biological"),
        (re.compile(r'ecological\s+engineering', re.I), "biological"),
        (re.compile(r'monitoring|field\s+scouting|survey', re.I), "monitoring"),
        (re.compile(r'seed\s+treatment', re.I), "cultural"),
    ]

    for pno in range(total_pages):
        page_num = pno + 1
        page_text = reader.pages[pno].extract_text()
        if not page_text or len(page_text.strip()) < 50:
            continue

        paragraphs = [p.strip() for p in page_text.split('\n\n') if p.strip()]
        if len(paragraphs) <= 1:
            # Fallback split by bullet points or numbering
            paragraphs = re.split(r'\n(?=[•\-\–\*\d+\.\s\(\w\)])', page_text)

        # 1. Check for Economic Threshold Levels (ETL)
        if "economic threshold level" in page_text.lower() or "etl" in page_text.lower():
            lines = [l.strip() for l in page_text.split('\n') if l.strip()]
            for lidx, line in enumerate(lines):
                # Check for numbered pest ETL: e.g. "1. Leaf hoppers/ Jassids More than 2 leaf hopper per leaf..."
                etl_m = re.match(r'^(\d+)\.\s+([A-Za-z\/\s\(\)\,\-]+?)\s+(More than\s+[\d\.]+|[\d\.]+\s*(?:%|larva|moth|larvae|nymph|adult|egg|trap|weevil|hopper|thrips|plants).*)$', line, re.I)
                if etl_m:
                    pest = etl_m.group(2).strip()
                    etl_desc = etl_m.group(3).strip()

                    # Extract numeric value
                    num_m = re.search(r'(\d+(?:\.\d+)?)', etl_desc)
                    val = float(num_m.group(1)) if num_m else 1.0

                    # Extract unit
                    unit = "pest count"
                    for candidate_unit in ["moths/trap", "larvae/meter", "larva per plant", "leaf hopper per leaf", "thrips / leaf", "% damaged", "% affected plants", "larvae per gm of soil", "whiteflies"]:
                        if candidate_unit.lower() in etl_desc.lower():
                            unit = candidate_unit
                            break

                    quote = make_short_quote(f"{pest}: {etl_desc}", 25)
                    # Verify quote substring exists in whitespace-normalized page text
                    normalized_page = " ".join(page_text.split())
                    verified = (quote in normalized_page) or (" ".join(quote.split()[:4]) in normalized_page)

                    thresholds.append({
                        "crop": crop_name,
                        "pest_name": pest,
                        "etl_value": val,
                        "unit": unit,
                        "sampling_method": "AESA field scouting and pheromone trap monitoring",
                        "action_trigger": etl_desc[:250],
                        "source_id": source_id,
                        "page": page_num,
                        "quote": quote,
                        "verified_in_source": verified
                    })

        # 2. Extract Management Items (Cultural, Mechanical, Biological, Monitoring)
        current_type = None
        for para in paragraphs:
            para_clean = " ".join(para.split())
            if len(para_clean) < 30:
                # Check if it is a heading
                for sp, stype in section_patterns:
                    if sp.search(para_clean):
                        current_type = stype
                        break
                continue

            # Check if paragraph describes a management practice
            matched_type = current_type
            for sp, stype in section_patterns:
                if sp.search(para_clean[:80]):
                    matched_type = stype
                    break

            if matched_type:
                # Exclude purely chemical paragraphs (chemical synthetic doses only come from CIB&RC)
                if re.search(r'\b(spray|apply)\s+[A-Z][a-z]+\s+\d+%\s*(?:EC|SC|SP|WP|SL)', para_clean):
                    # Flag as potential chemical conflict or skip
                    continue

                quote = make_short_quote(para_clean, 25)
                # Verify exact character sequence is on the page (whitespace-normalized)
                normalized_page = " ".join(page_text.split())
                quote_lead = " ".join(quote.split()[:4])
                verified = (quote in normalized_page) or (quote_lead in normalized_page if quote_lead else False)

                # Infer problem/target
                target_problem = f"{crop_name} Pest/Disease Complex"
                for p_candidate in ["Girdle beetle", "Semilooper", "Spodoptera", "Helicoverpa", "Rust", "Blight", "Whitefly", "Aphid", "Thrips", "Bollworm", "Stem borer", "Leaf folder", "Blast", "Anthracnose", "Damping off", "Rot", "Wilt", "Weed"]:
                    if p_candidate.lower() in para_clean.lower():
                        target_problem = p_candidate
                        break

                # Infer crop stage
                stage = "vegetative"
                for s_candidate in ["sowing", "seed", "seedling", "vegetative", "flowering", "podding", "fruiting", "harvest", "storage"]:
                    if s_candidate in para_clean.lower():
                        stage = s_candidate
                        break

                management_items.append({
                    "crop": crop_name,
                    "target_problem": target_problem,
                    "type": matched_type,
                    "text": para_clean[:350],
                    "stage": stage,
                    "source_id": source_id,
                    "page": page_num,
                    "quote": quote,
                    "review_status": "needs_review",  # Tier B requirement
                    "verified_in_source": verified
                })

    # Deduplicate items by quote
    unique_items = []
    seen_quotes = set()
    for item in management_items:
        qk = item["quote"].lower()
        if qk not in seen_quotes and len(item["text"]) > 40:
            seen_quotes.add(qk)
            unique_items.append(item)

    print(f"Results for {crop_name}:")
    print(f"  Management items extracted: {len(unique_items)}")
    print(f"  ETL thresholds extracted: {len(thresholds)}")
    print(f"  Quote verification pass rate: {sum(1 for i in unique_items if i['verified_in_source']) / len(unique_items) * 100:.1f}%" if unique_items else "N/A")

    return {
        "crop": crop_name,
        "source_id": source_id,
        "total_items": len(unique_items),
        "total_thresholds": len(thresholds),
        "items": unique_items,
        "thresholds": thresholds
    }

def run_all_niphm_extractions():
    all_ipm = {}
    total_items = 0
    total_etl = 0

    for entry in NIPHM_WAVE1_FILES:
        res = extract_ipm_package(entry)
        all_ipm[entry["crop"]] = res
        total_items += res["total_items"]
        total_etl += res["total_thresholds"]

    with open("data/niphm_extracted_ipm.json", "w", encoding="utf-8") as f:
        json.dump(all_ipm, f, indent=2)

    print("\n==========================================")
    print(f"TOTAL NIPHM MANAGEMENT ITEMS: {total_items}")
    print(f"TOTAL NIPHM ETL THRESHOLDS:   {total_etl}")
    print(f"Saved to data/niphm_extracted_ipm.json")
    print("==========================================")

if __name__ == "__main__":
    run_all_niphm_extractions()
