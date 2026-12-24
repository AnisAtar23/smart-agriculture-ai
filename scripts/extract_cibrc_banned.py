"""
Parser for CIB&RC Banned, Refused Registration and Restricted Pesticides Register
Source: CIBRC-BANNED-RESTRICTED-2026
"""
import re
import sys
import json
import pypdf

def extract_banned_and_restricted(pdf_path: str):
    reader = pypdf.PdfReader(pdf_path)
    banned = []
    refused = []
    restricted = []

    full_text_by_page = {}
    for i, page in enumerate(reader.pages):
        full_text_by_page[i + 1] = page.extract_text()

    # Page 1 & 2: Banned for manufacture, import and use
    p1_p2 = full_text_by_page[1] + "\n" + full_text_by_page[2]
    # Match numbered items: e.g. "1. Alachlor ( S.O. 3951 (E)..."
    banned_matches = re.findall(r"(\d+)\.\s+([A-Za-z0-9\-\,\s\(\)\/\.]+?)(?=\n\s*\d+\.|\n\s*B\.|\Z)", p1_p2)
    for num, item_text in banned_matches:
        clean_text = item_text.strip().replace("\n", " ")
        # Extract substance name (before the first parenthesis or S.O.)
        name_match = re.match(r"^([A-Za-z0-9\-\s\/\,]+)", clean_text)
        substance = name_match.group(1).strip() if name_match else clean_text
        banned.append({
            "name": substance,
            "raw_text": clean_text[:200],
            "category": "banned",
            "page": 1 if int(num) <= 33 else 2
        })

    # Page 3: Refused registration
    p3 = full_text_by_page[3]
    refused_matches = re.findall(r"(\d+)\.\s+([A-Za-z0-9\-\,\s\(\)\/\.]+?)(?=\n\s*\d+\.|\Z)", p3)
    for num, item_text in refused_matches:
        clean_text = item_text.strip().replace("\n", " ")
        name_match = re.match(r"^([A-Za-z0-9\-\s\/\,]+)", clean_text)
        substance = name_match.group(1).strip() if name_match else clean_text
        refused.append({
            "name": substance,
            "raw_text": clean_text[:200],
            "category": "refused_registration",
            "page": 3
        })

    # Page 4, 5, 6: Restricted in use
    p4_6 = full_text_by_page[4] + "\n" + full_text_by_page[5] + "\n" + full_text_by_page[6]
    # Matches numbered items
    restricted_matches = re.findall(r"(\d+)\.\s+([A-Za-z0-9\-\s\(\)]+?)\n(.*?)(?=\n\s*\d+\.|\Z)", p4_6, re.DOTALL)
    for num, name, details in restricted_matches:
        clean_name = name.strip().replace("\n", " ")
        clean_details = details.strip().replace("\n", " ")
        restricted.append({
            "name": clean_name,
            "details": clean_details[:300],
            "category": "restricted",
            "page": 4 if int(num) <= 6 else (5 if int(num) <= 12 else 6)
        })

    result = {
        "banned": banned,
        "refused": refused,
        "restricted": restricted
    }
    return result

if __name__ == "__main__":
    pdf = r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_banned_restricted_pesticides.pdf"
    res = extract_banned_and_restricted(pdf)
    print(f"Extracted {len(res['banned'])} banned pesticides, {len(res['refused'])} refused, {len(res['restricted'])} restricted.")
    with open("data/cibrc_banned_restricted_extracted.json", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print("Saved to data/cibrc_banned_restricted_extracted.json")

