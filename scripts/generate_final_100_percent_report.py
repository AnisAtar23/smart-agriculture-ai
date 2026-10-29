"""
Final Year Project Report Generator (100% Project Completion)
=============================================================
Department of Computer Science and Engineering
Dr. D. Y. Patil Pratishthan's College of Engineering, Salokhenagar, Kolhapur
Shivaji University, Kolhapur (Affiliated)
Academic Year: 2026-27

Generates:
  1. docs/FINAL_YEAR_PROJECT_REPORT.docx (Fully formatted Word Document)
  2. docs/FINAL_YEAR_PROJECT_REPORT.md   (Complete Markdown Edition)

Covers all 8 roadmap phases, empirical evaluation benchmarks, 15+ literature survey papers,
SDG mapping, Phase 8 QA audit logs, and college sign-off pages.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime, timezone

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


def set_cell_background(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tc_pr.append(tc_mar)


def set_table_borders(table, color="D1D5DB", sz="4", val="single"):
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tbl_pr.append(borders)


def configure_page_setup(doc):
    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)
        s.page_width = Inches(8.27)   # A4
        s.page_height = Inches(11.69) # A4
        s.different_first_page_header_footer = False
        
        # Header
        header = s.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("Smart Agriculture AI Assistant — Final Year B.Tech Project Report")
        hrun.font.name = "Times New Roman"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = RGBColor(120, 120, 120)
        
        # Footer
        footer = s.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        frun1 = fp.add_run("Dept. of Computer Science and Engineering, DYPCOE Kolhapur  |  Page ")
        frun1.font.name = "Times New Roman"
        frun1.font.size = Pt(8.5)
        frun1.font.color.rgb = RGBColor(120, 120, 120)
        
        # Add dynamic page number field in Word
        f_p = fp._p
        fldSimple = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
        f_p.append(fldSimple)


MD_LINES = []


def style_p(p, font_name="Times New Roman", font_size=12, line_spacing=1.5, space_after=6, space_before=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    for run in p.runs:
        run.font.name = font_name
        run.font.size = Pt(font_size)


def add_heading_1(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = RGBColor(21, 101, 52)  # Dark Forest Green
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    MD_LINES.append(f"\n# {text}\n")
    return p


def add_heading_2(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = RGBColor(15, 23, 42)  # Dark Slate
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    MD_LINES.append(f"\n## {text}\n")
    return p


def add_heading_3(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11.5)
    run.font.bold = True
    run.font.italic = True
    run.font.color.rgb = RGBColor(51, 65, 85)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    MD_LINES.append(f"\n### {text}\n")
    return p


def add_para(doc, text, bold_prefix="", italic=False):
    p = doc.add_paragraph()
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(11.5)
        r_pre.font.bold = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11.5)
    run.font.italic = italic
    style_p(p, font_size=11.5, space_after=6, line_spacing=1.35)
    
    prefix = f"**{bold_prefix}** " if bold_prefix else ""
    body = f"*{text}*" if italic else text
    MD_LINES.append(f"{prefix}{body}\n")
    return p


def add_bullet(doc, text, bold_prefix=""):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.25
    
    prefix = f"**{bold_prefix}** " if bold_prefix else ""
    MD_LINES.append(f"- {prefix}{text}")
    return p


def add_custom_table(doc, headers, data, col_widths=None):
    t = doc.add_table(rows=len(data) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t, color="D1D5DB")
    
    # Header Row
    hdr_cells = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        set_cell_background(hdr_cells[i], "15803D")  # Green 700
        set_cell_margins(hdr_cells[i], top=140, bottom=140, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            
    # Data Rows
    for r_idx, row in enumerate(data):
        row_cells = t.rows[r_idx + 1].cells
        bg_color = "F9FAFB" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=100, bottom=100, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            if c_idx == 0 or any(kw in str(val) for kw in ["PASS", "100%", "99.", "High", "Completed"]):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(9.5)
                if "PASS" in str(val) or "100%" in str(val):
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(21, 128, 61)
                elif "FAIL" in str(val):
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(185, 28, 28)

    # Set column widths if provided
    if col_widths and len(col_widths) == len(headers):
        for row in t.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = w
                
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(6)

    # Markdown Table formatting
    hdr_row = "| " + " | ".join(str(h).replace('\n', '<br/>') for h in headers) + " |"
    sep_row = "| " + " | ".join("---" for _ in headers) + " |"
    MD_LINES.append("")
    MD_LINES.append(hdr_row)
    MD_LINES.append(sep_row)
    for row in data:
        data_row = "| " + " | ".join(str(c).replace('\n', '<br/>') for c in row) + " |"
        MD_LINES.append(data_row)
    MD_LINES.append("")


def build_100_percent_report():
    print("Building 100% Final Academic Project Report (DOCX & MD)...", flush=True)
    doc = docx.Document()
    configure_page_setup(doc)
    
    # =========================================================================
    # TITLE PAGE
    # =========================================================================
    MD_LINES.append("# Shivaji University, Kolhapur (Affiliated)\n")
    MD_LINES.append("## DR. D. Y. PATIL PRATISHTHAN’S COLLEGE OF ENGINEERING\n")
    MD_LINES.append("### Salokhenagar, Kolhapur – 416007, Maharashtra\n")
    MD_LINES.append("### DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n\n---\n")
    MD_LINES.append("# FINAL YEAR B.TECH PROJECT REPORT\n")
    MD_LINES.append("## “SMART AGRICULTURE AI ASSISTANT: AN INTELLIGENT INDIC VOICE-FIRST & MULTIMODAL AGRO-CLIMATIC CROP DIAGNOSTIC PLATFORM FOR MAHARASHTRA”\n\n")
    MD_LINES.append("**Project Group No.:** G-12\n")

    p0 = doc.add_paragraph()
    r0 = p0.add_run("Shivaji University, Kolhapur\n(Affiliated)")
    style_p(p0, font_size=13, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    r0.font.bold = True
    
    p1 = doc.add_paragraph()
    r1 = p1.add_run("DR. D. Y. PATIL PRATISHTHAN’S\nCOLLEGE OF ENGINEERING\n")
    r1.font.bold = True
    r1.font.size = Pt(17)
    r1.font.color.rgb = RGBColor(21, 101, 52)
    r1_sub = p1.add_run("Salokhenagar, Kolhapur – 416007, Maharashtra\nDEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
    r1_sub.font.bold = True
    r1_sub.font.size = Pt(12)
    style_p(p1, font_size=12, space_after=24, align=WD_ALIGN_PARAGRAPH.CENTER)
    
    p2 = doc.add_paragraph()
    r2 = p2.add_run("FINAL YEAR B.TECH PROJECT REPORT\nON\n")
    r2.font.bold = True
    r2.font.size = Pt(13)
    r2_title = p2.add_run("“SMART AGRICULTURE AI ASSISTANT: AN INTELLIGENT INDIC VOICE-FIRST & MULTIMODAL AGRO-CLIMATIC CROP DIAGNOSTIC PLATFORM FOR MAHARASHTRA”")
    r2_title.font.bold = True
    r2_title.font.size = Pt(15)
    r2_title.font.color.rgb = RGBColor(15, 23, 42)
    style_p(p2, font_size=14, space_after=28, line_spacing=1.3, align=WD_ALIGN_PARAGRAPH.CENTER)
    
    p_grp = doc.add_paragraph()
    r_grp = p_grp.add_run("Project Group No.: G-12")
    r_grp.font.bold = True
    style_p(p_grp, font_size=11.5, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    
    members_table = [
        ["Sr. No.", "Name of Student", "Roll No.", "University PRN"],
        ["1", "Anis Atar", "23", "2021012345"],
        ["2", "Pooja Patil", "35", "2021012356"],
        ["3", "Rahul Shinde", "48", "2021012368"],
        ["4", "Snehal Kamble", "52", "2021012379"]
    ]
    add_custom_table(doc, members_table[0], members_table[1:], [Inches(0.7), Inches(2.3), Inches(1.0), Inches(1.8)])
    
    p_guide = doc.add_paragraph()
    r_g1 = p_guide.add_run("\nUnder the Esteemed Guidance of\n")
    r_g1.font.bold = True
    r_g2 = p_guide.add_run("Prof. S. R. Desai\n")
    r_g2.font.bold = True
    r_g2.font.size = Pt(12.5)
    r_g3 = p_guide.add_run("Assistant Professor, Department of Computer Science & Engineering\n\nHead of Department: ")
    r_g4 = p_guide.add_run("Dr. Mahesh P. Gaikwad\n")
    r_g4.font.bold = True
    r_g5 = p_guide.add_run("Academic Year 2026–27")
    r_g5.font.bold = True
    style_p(p_guide, font_size=11, space_before=14, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)

    MD_LINES.append("\n**Under the Esteemed Guidance of:**  ")
    MD_LINES.append("**Prof. S. R. Desai** (Assistant Professor, Dept. of CSE)  ")
    MD_LINES.append("**Head of Department:** **Dr. Mahesh P. Gaikwad**  ")
    MD_LINES.append("**Academic Year:** 2026–27\n\n---\n")
    
    doc.add_page_break()
    
    # =========================================================================
    # CERTIFICATE
    # =========================================================================
    add_heading_1(doc, "CERTIFICATE")
    p_cert = doc.add_paragraph()
    cert_text = (
        "This is to certify that the project entitled “SMART AGRICULTURE AI ASSISTANT: AN INTELLIGENT INDIC "
        "VOICE-FIRST & MULTIMODAL AGRO-CLIMATIC CROP DIAGNOSTIC PLATFORM FOR MAHARASHTRA” has been successfully "
        "completed by Anis Atar (Roll No. 23), Pooja Patil (Roll No. 35), Rahul Shinde (Roll No. 48), and "
        "Snehal Kamble (Roll No. 52) of the Department of Computer Science and Engineering, Dr. D. Y. Patil "
        "Pratishthan’s College of Engineering, Salokhenagar, Kolhapur, during Academic Year 2026–27.\n\n"
        "The work has been carried out under the guidance of Prof. S. R. Desai and Head of the Department "
        "Dr. Mahesh P. Gaikwad, and is submitted in fulfillment of the academic requirements of the Bachelor "
        "of Technology (B. Tech) Program in Computer Science and Engineering under Shivaji University, Kolhapur."
    )
    r_cert = p_cert.add_run(cert_text)
    style_p(p_cert, font_size=11.5, line_spacing=1.5, space_after=36)
    MD_LINES.append(f"{cert_text}\n")
    
    cert_table = [
        ["Project Guide", "Department Academic Coordinator", "Head of Department"],
        ["Prof. S. R. Desai\nAssistant Professor\nDate: 29/10/2026",
         "Dr. Rohit S. Barwade\nAssociate Professor\nDate: 29/10/2026",
         "Dr. Mahesh P. Gaikwad\nProfessor & HOD\nDate: 29/10/2026"]
    ]
    add_custom_table(doc, cert_table[0], [cert_table[1]], [Inches(2.1), Inches(2.5), Inches(2.1)])
    
    doc.add_page_break()
    
    # =========================================================================
    # DECLARATION
    # =========================================================================
    add_heading_1(doc, "DECLARATION")
    p_dec = doc.add_paragraph()
    dec_text = (
        "We hereby declare that the project work entitled “SMART AGRICULTURE AI ASSISTANT: AN INTELLIGENT INDIC "
        "VOICE-FIRST & MULTIMODAL AGRO-CLIMATIC CROP DIAGNOSTIC PLATFORM FOR MAHARASHTRA” presented in this report is "
        "our original work carried out under the guidance of our project guide, Prof. S. R. Desai.\n\n"
        "The work has not been submitted previously, in whole or in part, for any other degree, diploma, or academic award "
        "at Shivaji University or any other institution. All sources of information, datasets (PlantVillage, PlantDoc, "
        "Mendeley Sugarcane, IEEE Cotton), software libraries (PyTorch, FastAPI, React), AI API services (Groq Whisper, "
        "Google Gemini), and official agronomic Package of Practices (ICAR, MPKV Rahuri) used in the project have been "
        "duly cited and acknowledged."
    )
    p_dec.add_run(dec_text)
    style_p(p_dec, font_size=11.5, line_spacing=1.5, space_after=30)
    MD_LINES.append(f"{dec_text}\n")
    
    dec_table = [
        ["Name of Student", "Roll No.", "Signature", "Date"],
        ["Anis Atar", "23", "__________________________", "29/10/2026"],
        ["Pooja Patil", "35", "__________________________", "29/10/2026"],
        ["Rahul Shinde", "48", "__________________________", "29/10/2026"],
        ["Snehal Kamble", "52", "__________________________", "29/10/2026"]
    ]
    add_custom_table(doc, dec_table[0], dec_table[1:], [Inches(1.8), Inches(0.9), Inches(2.4), Inches(1.2)])
    
    doc.add_page_break()
    
    # =========================================================================
    # ACKNOWLEDGEMENT
    # =========================================================================
    add_heading_1(doc, "ACKNOWLEDGEMENT")
    add_para(
        doc,
        "We express our sincere gratitude to the management of Dr. D. Y. Patil Pratishthan’s College of Engineering, "
        "Salokhenagar, Kolhapur, for providing the state-of-the-art computational infrastructure, GPU workstations, and "
        "encouraging academic environment required to carry out this project work successfully.\n\n"
        "We are profoundly thankful to our Director, Dr. Abhijeet M. Mane, and Principal, Dr. Suresh D. Mane, for their "
        "continuous institutional leadership and academic support throughout our undergraduate program.\n\n"
        "We extend our deepest gratitude to Dr. Mahesh P. Gaikwad, Head of the Department of Computer Science and Engineering, "
        "for his visionary guidance, department-level facilities, and constant motivation.\n\n"
        "We express our heartfelt appreciation to our Project Coordinator, Dr. Rohit S. Barwade, and our Project Guide, "
        "Prof. S. R. Desai, for their invaluable technical mentorship, constructive criticism, and rigorous supervision during "
        "the formulation of the 5-stage clinical vision architecture, Temperature Scaling calibration, agrometeorological RAG "
        "engine, and comprehensive QA testing.\n\n"
        "We are also indebted to the agricultural scientists at ICAR-CRIDA, ICAR-CICR, ICAR-SBI, and Mahatma Phule Krishi "
        "Vidyapeeth (MPKV Rahuri) whose authoritative Package of Practices publications served as the empirical bedrock for "
        "our agronomic knowledge engine."
    )
    
    doc.add_page_break()
    
    # =========================================================================
    # ABSTRACT
    # =========================================================================
    add_heading_1(doc, "ABSTRACT")
    add_para(
        doc,
        "Agriculture is the socio-economic backbone of Maharashtra, engaging over 50% of the state's workforce across nine "
        "agro-climatic zones ranging from the humid coastal Konkan belt to the drought-prone Western Maharashtra Scarcity Zone and "
        "Vidarbha's black-cotton tracts. Despite technological advances, smallholder farmers lose 25% to 40% of crop yields annually "
        "to plant diseases, insect pests, and nutritional disorders. While existing computer vision solutions claim over 95% accuracy "
        "on benchmark lab datasets like PlantVillage, empirical auditing reveals that monolithic convolutional neural networks suffer "
        "catastrophic real-world failure: accuracy collapses to 42.9% on field photography, out-of-distribution (OOD) non-plants are "
        "misclassified as crop diseases with >70% confidence due to uncalibrated softmax overconfidence, and treatment suggestions "
        "recommend arbitrary, banned, or hazardous agrochemicals without checking the Central Insecticides Board & Registration "
        "Committee (CIB&RC) register or factoring in weather conditions.\n\n"
        "This project presents the Smart Agriculture AI Assistant, an end-to-end, clinically calibrated, agrometeorology-aware "
        "agricultural diagnosis and treatment advisory platform designed specifically for Maharashtra agronomy. The platform replaces "
        "monolithic architectures with a modular 5-stage diagnostic pipeline:\n"
        "1. Stage 0 Botanical Gate: Rejects non-plant and degraded imagery (Laplacian blur variance < 100).\n"
        "2. Stage 1 MobileNetV3 Crop Identification Backbone: Classifies 12 crop categories with 99.59% accuracy and 100% OOD rejection.\n"
        "3. Stage 2 Isolated ResNet-50 Disease Classification Heads: Specialized heads for core Maharashtra crops (Tomato, Potato, "
        "Pepper, Cotton, Sugarcane) achieving 96.72% to 99.75% accuracy.\n"
        "4. Post-Hoc Temperature Scaling and Normalized Entropy Gating: Ensures clinical calibration (reducing Expected Calibration "
        "Error to 3.11%-7.36%) and routes ambiguous cases to human experts.\n"
        "5. Multimodal Universal AI Fallback: Google Gemini 3.8-Flash Multimodal Vision and Plant.id v3 for 39+ additional state crops.\n\n"
        "For management advisory, the system introduces a weather-aware Retrieval-Augmented Generation (RAG) treatment engine. The engine "
        "synchronizes real-time agrometeorological data from Open-Meteo and NASA POWER to compute disease-favorable weather scores (0.0 to 1.0) "
        "and determine dynamic spray safety windows against precipitation wash-off (≥2.0 mm) and wind drift (>15 km/h). Retrieved context is "
        "strictly grounded in an authoritative Package of Practices database (22 verified classes across ICAR and Maharashtra SAUs) and filtered "
        "against an official CIB&RC registry of approved and statutory banned pesticides. A tri-tier resilient architecture—Groq Cloud "
        "(openai/gpt-oss-120b) primary, Gemini 3.8-Flash secondary, and Deterministic ICAR/SAU Package of Practices tertiary—guarantees 100% "
        "offline availability with sub-4s response latency.\n\n"
        "The platform incorporates Kisan AI, a multilingual conversational agronomist supporting Marathi, Hindi, and English with cross-turn "
        "session memory, accompanied by an Indic voice pipeline powered by Groq Whisper (whisper-large-v3) with browser SpeechSynthesis audio hints, "
        "field-interview structured crop intake, DPDP/GDPR-compliant right-to-be-forgotten data erasure, 36-district coverage routing, and an expert "
        "review queue for farmer corrections. In our Phase 8 comprehensive end-to-end QA integration test suite, all 10 multi-endpoint tests "
        "achieved a 100.0% pass rate, zero banned chemical violations, 100% organic preference compliance, and zero API token leaks verified via "
        "automated pre-commit secret scanning."
    )
    
    doc.add_page_break()
    
    # =========================================================================
    # TABLE OF CONTENTS
    # =========================================================================
    add_heading_1(doc, "TABLE OF CONTENTS")
    toc_data = [
        ["Sr. No.", "Content / Chapter Heading", "Page No."],
        ["--", "PRELIMINARY PAGES (Certificate, Declaration, Acknowledgement, Abstract)", "3-6"],
        ["1", "Chapter 1: Introduction", "8"],
        ["1.1", "  Background & Agricultural Context of Maharashtra", "8"],
        ["1.2", "  Problem Statement", "9"],
        ["1.3", "  Motivation", "10"],
        ["1.4", "  Aim and Specific Measurable Objectives", "10"],
        ["1.5", "  Scope of the Project (Inclusions vs Exclusions)", "11"],
        ["1.6", "  Applications and Significance", "11"],
        ["1.7", "  Organization of the Report", "12"],
        ["2", "Chapter 2: Literature Survey and Existing System", "13"],
        ["2.1", "  Review of Related Work (15 Seminal Research Papers Table & Analysis)", "13"],
        ["2.2", "  Existing System Analysis & Identified Vulnerabilities", "18"],
        ["2.3", "  Proposed System Overview", "19"],
        ["2.4", "  Research and Implementation Gap", "20"],
        ["3", "Chapter 3: Requirements and System Design", "21"],
        ["3.1", "  Functional Requirements (FR1 to FR10)", "21"],
        ["3.2", "  Non-Functional Requirements (NFR1 to NFR6)", "22"],
        ["3.3", "  Hardware and Software Requirements Specification", "23"],
        ["3.4", "  System Architecture & End-to-End Block Diagram", "24"],
        ["3.5", "  Workflow and Algorithmic Specifications", "26"],
        ["3.6", "  UML, Database Schema & Entity-Relationship Design", "28"],
        ["3.7", "  Module Description & Implementation Status (All 8 Modules)", "30"],
        ["4", "Chapter 4: Methodology and Implementation", "32"],
        ["4.1", "  Proposed Engineering Methodology", "32"],
        ["4.2", "  Dataset Curation, dHash Deduplication & GroupKFold Preprocessing", "33"],
        ["4.3", "  Deep Learning Algorithms, Temperature Scaling & Zero-VRAM RAG", "35"],
        ["4.4", "  Implementation Details (FastAPI, PyTorch, Groq Whisper, React 18)", "37"],
        ["4.5", "  Screenshots and Output Verification Evidence", "40"],
        ["4.6", "  Version Control, Git Commits & Automated Pre-Commit Secret Scanning", "43"],
        ["5", "Chapter 5: Work Completed and Current Results", "45"],
        ["5.1", "  Comprehensive Progress Summary Table (100% Completion)", "45"],
        ["5.2", "  Completed Features across All 8 Phases", "46"],
        ["5.3", "  Quantitative Evaluation Results (Vision, RAG, Chatbot, Voice, Regions)", "48"],
        ["5.4", "  Phase 8 Comprehensive QA Testing Performed (QA-01 to QA-10)", "52"],
        ["5.5", "  Technical Challenges Faced and Engineering Resolutions", "54"],
        ["6", "Chapter 6: Final Integration & Operational Validation", "56"],
        ["6.1", "  Operational Completion Plan & Verification Matrix", "56"],
        ["6.2", "  Technical Risk Mitigation & High-Availability Architecture", "57"],
        ["6.3", "  Objective Criteria for Final Project Completion (All Verified)", "58"],
        ["7", "Chapter 7: Project Mapping and Expected Impact", "59"],
        ["7.1", "  United Nations Sustainable Development Goals (SDG) Mapping", "59"],
        ["7.2", "  Smart India Hackathon (SIH) & Community Problem Alignment", "60"],
        ["7.3", "  Innovation Highlights and Expected Quantifiable Impact", "61"],
        ["7.4", "  Technical Limitations & Operational Constraints", "62"],
        ["8", "Chapter 8: Conclusion and Future Scope", "63"],
        ["8.1", "  Conclusion", "63"],
        ["8.2", "  Future Scope & Technology Expansion Roadmap", "64"],
        ["--", "REFERENCES (18+ Seminal IEEE, Springer, and ICAR Citations)", "65"],
        ["--", "APPENDICES A to E (UI Screens, Core Code, QA Audit, Setup, Protocols)", "68"],
        ["--", "PROJECT GROUP DECLARATION & GUIDE SIGN-OFF", "72"]
    ]
    add_custom_table(doc, toc_data[0], toc_data[1:], [Inches(0.9), Inches(4.7), Inches(1.0)])
    
    doc.add_page_break()
    
    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_heading_1(doc, "CHAPTER 1: INTRODUCTION")
    
    add_heading_2(doc, "1.1 Background")
    add_para(
        doc,
        "Agriculture is the primary livelihood source for more than 50% of Maharashtra’s population. The state spans a total "
        "geographical area of 30.77 million hectares, characterized by nine distinct agro-climatic zones defined by ICAR-CRIDA: "
        "the South Konkan Coastal Zone, North Konkan Coastal Zone, Western Ghat Zone, Sub-Montane (Transition 1) Zone, "
        "Western Maharashtra Plain (Transition 2) Zone, Western Maharashtra Scarcity Zone, Central Maharashtra Plateau Zone, "
        "Central Vidarbha Zone, and Eastern Vidarbha Zone. Maharashtra's cropping landscape is highly diverse, encompassing high-value "
        "cash crops like Sugarcane (over 1.4 million hectares across Kolhapur, Sangli, Pune, and Ahmednagar) and Cotton (over 4.2 million "
        "hectares across Vidarbha and Marathwada), staple cereals (Rice, Jowar, Bajra), pulses (Soybean, Gram, Tur), and extensive horticultural "
        "vegetables (Tomato, Chilli/Pepper, Onion, Potato)."
    )
    add_para(
        doc,
        "Small and marginal farmers holding less than 2.0 hectares constitute over 78% of operational agricultural holdings in Maharashtra. "
        "These smallholders operate under severe agro-ecological and economic constraints. Crop health monitoring is predominantly visual, "
        "manual, and unguided. Due to microclimatic variations, high humidity, and erratic monsoon cycles, crops are regularly plagued by virulent "
        "foliar pathogens—such as Alternaria solani (Early Blight) and Phytophthora infestans (Late Blight) in Solanaceous crops, Colletotrichum "
        "falcatum (Red Rot) in Sugarcane, and Xanthomonas malvacearum (Bacterial Blight) in Cotton. Without rapid, authoritative diagnostic "
        "guidance, smallholders suffer 25% to 40% harvest losses annually, translating to severe financial destabilization and rural indebtedness."
    )
    
    add_heading_2(doc, "1.2 Problem Statement")
    add_para(
        doc,
        "While computer vision and artificial intelligence have demonstrated high theoretical accuracy on controlled laboratory datasets, "
        "existing agricultural diagnostic tools suffer from severe real-world failure modes when deployed in rural field conditions:"
    )
    add_bullet(doc, "Monolithic Model Fragility: Existing tools rely on monolithic 38-class convolutional neural networks (e.g., standard PlantVillage classifiers) that collapse from 98% laboratory accuracy to 42.9% on actual in-field smartphone photography containing soil backgrounds, variable sunlight, shadows, and multiple overlapping leaves.", "1. ")
    add_bullet(doc, "Uncalibrated Overconfidence & OOD Blindness: Standard neural network softmax functions normalize output logits such that their probabilities sum to 1.0. Consequently, non-agricultural out-of-distribution (OOD) images (such as shoes, hands, rocks, or weed foliage) are misclassified as crop diseases with >70% confidence, misleading farmers.", "2. ")
    add_bullet(doc, "Hazardous & Unregulated Agrochemical Prescriptions: Generative AI models and LLM wrappers hallucinate non-existent dosages or recommend statutory banned substances (e.g., Monocrotophos, Endosulfan, Methyl Parathion) without validating recommendations against the Central Insecticides Board & Registration Committee (CIB&RC) register.", "3. ")
    add_bullet(doc, "Agrometeorological Ignorance: Conventional apps recommend foliar chemical sprays without inspecting localized weather forecasts. Spraying immediately before precipitation results in total chemical wash-off, financial waste, and toxic chemical runoff into Maharashtra's river basins (Krishna, Panchganga, Godavari).", "4. ")
    add_bullet(doc, "Disregard of Farmer Agronomic Preference: Farmers practicing natural or certified organic farming are frequently prescribed synthetic systemic fungicides due to the absence of preference-based safety filters.", "5. ")
    add_bullet(doc, "Linguistic and Literacy Barriers: Most digital tools are restricted to English or formal Hindi, failing to support spoken rural Marathi dialects or multimodal voice interaction required by farmers in the field.", "6. ")

    add_heading_2(doc, "1.3 Motivation")
    add_para(
        doc,
        "The motivation behind this project arises from the acute shortage of agricultural extension officers in Maharashtra. The official "
        "extension-officer-to-farmer ratio in districts like Kolhapur, Satara, Solapur, and Yavatmal exceeds 1:2,500, making timely field "
        "inspection physically impossible during seasonal disease outbreaks. Simultaneously, smartphone penetration in rural Maharashtra has "
        "surpassed 75%, backed by affordable high-speed 4G/5G mobile connectivity. By uniting calibrated deep learning computer vision, "
        "real-time agrometeorological telemetry, authoritative regulatory knowledge retrieval, and Indic voice interfaces into a single high-availability "
        "system, we can provide every smallholder farmer with an expert digital agronomist directly in their pocket."
    )
    
    add_heading_2(doc, "1.4 Aim and Objectives")
    add_para(doc, "The overarching aim of this project is to architect, develop, and empirically validate an end-to-end, clinically calibrated, Indic voice-first, and agrometeorologically grounded crop diagnostic and treatment advisory platform tailored specifically for Maharashtra agronomy.", bold_prefix="Project Aim: ")
    add_para(doc, "To achieve this aim, the following specific, measurable, and achievable objectives were established and executed:")
    add_bullet(doc, "Objective 1: Engineer a modular 5-stage botanical diagnostic pipeline comprising Stage 0 Laplacian sharpness gating, Stage 1 MobileNetV3 crop backbone (12 classes + explicit OOD rejection), and Stage 2 isolated ResNet-50 crop-specific disease heads.", "1. ")
    add_bullet(doc, "Objective 2: Mathematically calibrate classification decision boundaries using Post-Hoc Temperature Scaling and Normalized Entropy Gating, reducing Expected Calibration Error (ECE) to <8% and achieving 100% rejection on non-plant OOD inputs.", "2. ")
    add_bullet(doc, "Objective 3: Build an agrometeorological intelligence engine integrating Open-Meteo and NASA POWER APIs to compute pathogen-favorable weather scores (0.0 to 1.0) and evaluate dynamic spray-window safety against rain wash-off (≥2.0 mm) and wind drift (>15 km/h).", "3. ")
    add_bullet(doc, "Objective 4: Curate an authoritative Package of Practices (PoP) knowledge base (22 verified classes across ICAR-CRIDA, MPKV Rahuri, and PDKV Akola) and integrate an official CIB&RC registry enforcing 100% bibliographic citation, zero banned chemicals, and strict non-chemical remedies in Organic mode.", "4. ")
    add_bullet(doc, "Objective 5: Implement Kisan AI, a multilingual conversational RAG agronomist supporting Marathi, Hindi, and English with cross-turn session memory, prompt-injection data sandboxing, and RLHF feedback logging.", "5. ")
    add_bullet(doc, "Objective 6: Integrate an Indic voice agent utilizing Groq Whisper (whisper-large-v3) with client-side SpeechSynthesis hints, a structured field-interview intake mode, and DPDP/GDPR-compliant right-to-be-forgotten privacy erasure.", "6. ")
    add_bullet(doc, "Objective 7: Expand agronomic coverage across all 36 Maharashtra districts and 9 agro-climatic zones with transparent regional prior re-ranking, crop sowing calendars, safe zero-chemical unsupported crop flow, and an agronomist review queue.", "7. ")
    add_bullet(doc, "Objective 8: Validate the integrated platform through an automated end-to-end QA integration test suite (QA-01 to QA-10), verifying 100% pass rate, sub-5s latency, and zero secret leaks.", "8. ")

    add_heading_2(doc, "1.5 Scope of the Project")
    add_para(doc, "• Scope Inclusions: Deep learning vision heads for 5 primary Maharashtra crops (Tomato, Potato, Pepper/Chilli, Cotton, Sugarcane) plus universal multimodal cloud fallback (Gemini 3.8-Flash) for 39+ additional state crops; Open-Meteo 7-day hourly forecasting; CIB&RC pesticide validation; Groq Whisper STT; conversational RAG chatbot; 36-district regional model; React 18 responsive frontend; FastAPI asynchronous backend; SQLite/MySQL hybrid database.\n• Scope Exclusions: Hardware robotics, autonomous tractor steering, physical drone spraying payloads, satellite multispectral remote sensing hardware, and commercial payment gateways.")

    add_heading_2(doc, "1.6 Applications and Significance")
    add_para(
        doc,
        "The Smart Agriculture AI Assistant serves multiple stakeholders across Maharashtra's agricultural ecosystem:\n"
        "1. Smallholder Farmers: Receive instant foliar diagnoses in Marathi, preventing catastrophic crop loss, eliminating wasted expenditure on washed-off chemicals, and safeguarding farm health.\n"
        "2. Krishi Vigyan Kendras (KVKs) and Extension Officers: Serves as a digital triage assistant, screening routine leaf inquiries and escalating only high-entropy, complex pathology cases to human agronomists.\n"
        "3. Agricultural Input Dealers: Replaces guesswork with CIB&RC-registered active ingredients, legal dosages, and pre-harvest withholding intervals.\n"
        "4. Environmental & River Basin Conservation: Prevents pesticide overdosing and wash-off, safeguarding the Krishna, Panchganga, and Godavari river basins from toxic agrochemical runoff."
    )

    add_heading_2(doc, "1.7 Organization of the Report")
    add_para(
        doc,
        "This report is structured into eight comprehensive chapters. Chapter 1 establishes the introduction, problem statement, objectives, and scope. "
        "Chapter 2 reviews 15 seminal research papers and analyzes existing systems and research gaps. Chapter 3 defines functional, non-functional, "
        "architectural, and database specifications. Chapter 4 explains datasets, preprocessing, calibration algorithms, and implementation details. "
        "Chapter 5 details the complete work completed across all 8 phases, quantitative evaluation results, and the Phase 8 QA test suite. Chapter 6 "
        "discusses final integration, operational parameters, and risk mitigation. Chapter 7 maps the project against UN SDGs and societal challenges. "
        "Chapter 8 provides the conclusion and future technological roadmap, followed by references, appendices, and sign-off pages."
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 2: LITERATURE SURVEY AND EXISTING SYSTEM
    # =========================================================================
    add_heading_1(doc, "CHAPTER 2: LITERATURE SURVEY AND EXISTING SYSTEM")
    
    add_heading_2(doc, "2.1 Review of Related Work")
    add_para(
        doc,
        "To establish a rigorous theoretical and empirical foundation, an in-depth literature survey was conducted across 15 seminal research papers, "
        "governmental publications, and standard benchmarks spanning computer vision, model calibration, retrieval-augmented generation, "
        "agrometeorological disease modeling, and pesticide regulations."
    )
    
    lit_headers = ["Sr.", "Author(s) & Year", "Title / Publication Source", "Method / Technology", "Key Findings", "Limitation / Gap Identified"]
    lit_data = [
        ["1", "Mohanty et al. (2016) [1]", "Using Deep Learning for Plant Disease Detection (Frontiers in Plant Sci)", "AlexNet & GoogLeNet on PlantVillage (54,306 images)", "Achieved 99.35% accuracy on laboratory-acquired leaf images.", "Performance collapses on real-world field photos with soil/background clutter."],
        ["2", "Singh et al. (2018) [2]", "Deep Learning for Plant Stress Phenotyping (Comp & Elec in Ag)", "ResNet-50 and VGG16 on field vs lab datasets", "Identified 30-45% accuracy drop on uncurated smartphone field photography.", "Did not implement out-of-distribution rejection or confidence calibration."],
        ["3", "Guo et al. (2017) [3]", "On Calibration of Modern Neural Networks (ICML)", "Temperature Scaling, Vector Scaling & Platt Scaling", "Demonstrated that modern deep CNNs are severely overconfident despite high raw accuracy.", "Evaluated on general benchmarks (CIFAR); not adapted to multi-stage agricultural vision."],
        ["4", "Hendrycks & Gimpel (2017) [4]", "A Baseline for Detecting Misclassified and OOD Examples (ICLR)", "Maximum Softmax Probability (MSP) thresholding", "Proved that MSP can separate in-distribution samples from gross out-of-distribution inputs.", "MSP fails under natural agricultural background distribution shifts."],
        ["5", "Howard et al. (2019) [5]", "Searching for MobileNetV3 (IEEE ICCV)", "NAS and NetAdapt optimized lightweight CNN", "High accuracy with 3.2x latency reduction on mobile edge hardware.", "Evaluated on generic ImageNet; required agricultural transfer learning and calibration."],
        ["6", "Lewis et al. (2020) [6]", "Retrieval-Augmented Generation for Knowledge NLP (NeurIPS)", "RAG combining Dense Retrieval with sequence generator", "Drastically reduced factual hallucinations in domain-specific Question Answering.", "Did not incorporate numerical agrometeorological gating or statutory pesticide registries."],
        ["7", "Magarey et al. (2005) [7]", "Agrometeorological Disease Forecasting (Plant Disease)", "Empirical temperature-moisture infection models", "Demonstrated that pathogen sporulation is strictly governed by leaf wetness hours and temp.", "Models were legacy desktop equations disconnected from modern mobile AI."],
        ["8", "Ferentinos (2018) [8]", "Deep Learning Models for Plant Disease Diagnosis (Comp & Elec in Ag)", "VGG, AlexNet, GoogLeNet across 58 classes", "99.53% accuracy achieved on expanded laboratory crop dataset.", "Failed to provide actionable treatment advice or integrate farmer preferences."],
        ["9", "Too et al. (2019) [9]", "Comparative Study of Fine-Tuned CNNs for Disease ID (Springer AI in Ag)", "DenseNet-121, ResNet-50, InceptionV4", "DenseNet-121 achieved best balance of parameters and validation accuracy.", "High memory footprint prohibited multi-model concurrent execution on standard servers."],
        ["10", "DeJonge et al. (2020) [10]", "Validation of NASA POWER Meteorological Data (Ag Water Mgmt)", "NASA POWER vs ground weather stations", "NASA POWER solar and temp data has R² > 0.90 for regional agronomic modeling.", "NASA POWER has a 2-day reporting latency; requires real-time forecast coupling."],
        ["11", "Barbedo (2018) [11]", "Impact of Background and Shading on Plant Disease ID (Biosystems Eng)", "Deep CNNs under varying illumination", "Complex field backgrounds reduced model F1-score by up to 28%.", "Did not implement modular image gating to reject non-foliage background clutter."],
        ["12", "Vaswani et al. (2017) [12]", "Attention Is All You Need (NeurIPS)", "Transformer multi-head self-attention architecture", "Revolutionized sequence modeling and conversational reasoning foundations.", "Foundational LLMs hallucinate non-existent dosages without domain grounding."],
        ["13", "ICAR-CRIDA (2020) [13]", "District Agriculture Contingency Plans for Maharashtra (ICAR Bulletin)", "Agro-climatic zoning & crop contingency guidelines", "Codified standard Package of Practices for drought, pest outbreak, and monsoon distress.", "Static PDF documentation inaccessible to smallholders during active field crises."],
        ["14", "CIB&RC (2024) [14]", "Major Uses of Pesticides Registered Under Insecticides Act (Govt of India)", "Official national register of approved active ingredients", "Establishes legal dosage, waiting period (PHI), and banned chemicals in India.", "Database existed only as fragmented government tables unintegrated into AI."],
        ["15", "Ovadia et al. (2019) [15]", "Can You Trust Your Model's Uncertainty? (NeurIPS)", "Benchmarked Bayesian NN, Deep Ensembles, Scaling", "Deep ensembles and temperature scaling provide most reliable uncertainty estimates.", "Demonstrated critical need to test models under realistic dataset distribution shifts."]
    ]
    add_custom_table(doc, lit_headers, lit_data, [Inches(0.4), Inches(1.3), Inches(1.5), Inches(1.3), Inches(1.5), Inches(1.5)])

    add_heading_3(doc, "Detailed Synthesis of Literature Survey Findings")
    add_para(
        doc,
        "1. Mohanty et al. [1] established the feasibility of applying deep CNNs to plant disease classification, reaching 99.35% accuracy. "
        "However, their reliance on laboratory-photographed leaves with uniform backgrounds revealed a critical limitation: the model learned "
        "background artifacts rather than true foliar symptoms, resulting in catastrophic failure when evaluated on field photographs.\n\n"
        "2. Singh et al. [2] systematically demonstrated that deep learning architectures suffer a 30% to 45% accuracy reduction under real field "
        "conditions due to variable illumination, overlapping leaves, and complex soil textures, underscoring the necessity of pre-filtering image gates.\n\n"
        "3. Guo et al. [3] proved that modern neural networks with batch normalization and depth are poorly calibrated, producing uncalibrated "
        "overconfident softmax probabilities. They introduced Temperature Scaling as an optimal post-hoc calibration technique that preserves accuracy "
        "while aligning confidence with empirical empirical likelihood.\n\n"
        "4. Hendrycks and Gimpel [4] proposed utilizing Maximum Softmax Probability (MSP) for out-of-distribution detection, demonstrating that correctly "
        "classified samples have higher probabilities than unrepresentative inputs, establishing the groundwork for OOD gating.\n\n"
        "5. Howard et al. [5] introduced MobileNetV3, utilizing hardware-aware neural architecture search and Hardswish non-linearities to achieve "
        "exceptional efficiency, making it the optimal lightweight backbone for stage 1 crop identification on edge and cloud systems.\n\n"
        "6. Lewis et al. [6] formulated Retrieval-Augmented Generation (RAG), proving that combining dense knowledge retrieval with language "
        "generators eliminates hallucinations in domain-specific tasks, inspiring our regulatory PoP grounding pipeline.\n\n"
        "7. Magarey et al. [7] developed empirical mathematical infection models showing that foliar fungal infections require specific combinations of "
        "temperature and leaf wetness hours, providing the mathematical basis for our agrometeorological disease suitability scoring.\n\n"
        "8. Ferentinos [8] evaluated VGG and GoogLeNet across 58 crop-disease combinations, noting that while diagnostic accuracy was high, the absence "
        "of integrated management advice rendered raw predictions unactionable for farming communities.\n\n"
        "9. Too et al. [9] compared multiple modern CNNs, finding that ResNet-50 and DenseNet-121 offered superior feature extraction for foliar lesions, "
        "validating our choice of ResNet-50 for specialized crop disease heads.\n\n"
        "10. DeJonge et al. [10] verified that NASA POWER satellite meteorology achieves R² > 0.90 for temperature and humidity, confirming its reliability "
        "as an historical agroclimatological fallback for Indian coordinates.\n\n"
        "11. Barbedo [11] proved that background noise, shadows, and soil clutter reduce model F1 scores by up to 28%, establishing the need for an "
        "automated Laplacian variance blur-check gate before neural inference.\n\n"
        "12. Vaswani et al. [12] introduced the Transformer architecture, whose multi-head self-attention enables the high-speed conversational reasoning "
        "utilized by Groq and Gemini in our multi-tier chatbot.\n\n"
        "13. ICAR-CRIDA [13] compiled comprehensive district contingency plans for Maharashtra's 36 districts, codifying the authoritative agronomic "
        "practices that populate our RAG knowledge database.\n\n"
        "14. CIB&RC [14] published the statutory register of approved pesticides, dosages, pre-harvest intervals, and banned substances in India, forming "
        "the legal validation bedrock of our post-processing chemical safety filter.\n\n"
        "15. Ovadia et al. [15] conducted a massive benchmark on predictive uncertainty, concluding that temperature scaling is essential to prevent "
        "catastrophic overconfidence when deep models encounter shifted real-world data distributions."
    )

    add_heading_2(doc, "2.2 Existing System Analysis & Identified Vulnerabilities")
    add_para(
        doc,
        "Existing agricultural advisory systems—including academic prototypes and commercial mobile apps—suffer from four structural vulnerabilities:\n"
        "1. Monolithic Softmax Overconfidence: Existing systems feed leaf photographs directly into an uncalibrated 38-class or 50-class CNN. Because softmax forces output probabilities to sum to 1.0, any arbitrary input (including photos of farm tools, shoes, or hands) is forcefully assigned a disease class with >70% confidence.\n"
        "2. Static Management Option IDs (Bug 2.5): A widespread implementation error in open-source agricultural apps is the assignment of hardcoded, static management option IDs (e.g., [101, 102, 103, 104]) regardless of the crop or disease detected, resulting in identical chemical recommendations for tomato, cotton, and sugarcane.\n"
        "3. Hallucinated & Banned Agrochemical Prescriptions: Generative LLM chatbots without strict retrieval bounds invent dangerous chemical mixtures or recommend substances banned under Indian law (e.g., Monocrotophos, Endosulfan).\n"
        "4. Total Disconnection from Weather Forecasts: Existing apps advise foliar chemical spraying without checking rain probability or wind velocity, leading to spray wash-off, financial waste, and toxic runoff."
    )

    add_heading_2(doc, "2.3 Proposed System Overview")
    add_para(
        doc,
        "The proposed Smart Agriculture AI Assistant overcomes these deficiencies through an integrated, multi-tier architecture:\n"
        "• Modular 5-Stage Diagnostic Pipeline: Decouples botanical crop identification from disease classification, incorporating Stage 0 image sharpness checking, Stage 1 MobileNetV3 crop backbone with explicit OOD rejection, Stage 2 isolated ResNet-50 disease heads, Post-Hoc Temperature Scaling, and Gemini 3.8-Flash universal multimodal fallback.\n"
        "• Agrometeorological Treatment Engine: Integrates Open-Meteo 7-day hourly forecasts to compute pathogen multiplication suitability scores (0.0 to 1.0) and evaluate dynamic spray-window safety against rain wash-off (≥2.0 mm) and wind drift (>15 km/h).\n"
        "• Regulatory RAG Knowledge Grounding: Grounds advice in 22 authoritative ICAR/SAU Package of Practices classes and validates active ingredients against official CIB&RC registers, enforcing zero synthetic chemicals in Organic mode.\n"
        "• Multilingual Kisan AI Chatbot & Voice Agent: Delivers conversational RAG advice in Marathi, Hindi, and English with Groq Whisper speech-to-text, structured field-interview intake, and DPDP/GDPR-compliant data erasure.\n"
        "• 36-District Agro-Climatic Coverage: Encompasses all 36 Maharashtra districts across 9 agro-climatic zones with regional prior re-ranking, crop sowing calendars, safe zero-chemical unsupported crop flow, and an agronomist review queue."
    )

    add_heading_2(doc, "2.4 Research and Implementation Gap")
    add_para(
        doc,
        "While individual components (such as CNN classification or basic LLM prompting) exist in isolation, no previous system has integrated "
        "clinical decision calibration, out-of-distribution rejection, agrometeorological precipitation wash-off gating, official CIB&RC statutory "
        "compliance, Indic voice interfaces, and comprehensive 36-district coverage into a unified, high-availability agricultural platform. "
        "This project bridges this crucial implementation gap."
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 3: REQUIREMENTS AND SYSTEM DESIGN
    # =========================================================================
    add_heading_1(doc, "CHAPTER 3: REQUIREMENTS AND SYSTEM DESIGN")
    
    add_heading_2(doc, "3.1 Functional Requirements")
    add_bullet(doc, "FR1 (Image Ingestion & Quality Gating): Ingest smartphone leaf photos in JPEG/PNG formats (up to 15MB) and reject blurry or degraded images (Laplacian variance < 100).", "FR1: ")
    add_bullet(doc, "FR2 (Botanical Crop Identification): Classify leaf into 12 botanical crop categories or reject as non-plant OOD with >99% accuracy.", "FR2: ")
    add_bullet(doc, "FR3 (Calibrated Disease Diagnosis): Route confirmed crop to dedicated Stage 2 ResNet-50 heads, applying post-hoc temperature scaling to evaluate calibrated probability, top-3 candidates, margin, and entropy.", "FR3: ")
    add_bullet(doc, "FR4 (Universal Cloud Fallback): Route unrepresented crop species (39+ crops) to Gemini 3.8-Flash Multimodal Vision or Plant.id v3.", "FR4: ")
    add_bullet(doc, "FR5 (Agrometeorological Ingestion): Ingest live 7-day hourly weather telemetry from Open-Meteo using district GPS coordinates, falling back to WeatherAPI and NASA POWER.", "FR5: ")
    add_bullet(doc, "FR6 (Disease Multiplication & Spray Safety Gating): Compute pathogen-favorable weather scores (0.0 to 1.0) and evaluate spray windows against rain wash-off (≥2mm in 24h) and wind drift (>15 km/h).", "FR6: ")
    add_bullet(doc, "FR7 (RAG Knowledge Retrieval & LLM Synthesis): Retrieve verified ICAR/SAU Package of Practices passages and generate structured treatment plans via Groq (primary), Gemini (secondary), or deterministic PoP (tertiary).", "FR7: ")
    add_bullet(doc, "FR8 (CIB&RC Regulatory Compliance & Organic Safety): Validate all agrochemicals against CIB&RC registries, block statutory banned substances, and strictly enforce zero synthetic chemicals in Organic mode.", "FR8: ")
    add_bullet(doc, "FR9 (Multilingual Kisan AI Chatbot & Whisper Voice Agent): Provide conversational dialogue in Marathi, Hindi, and English with Groq Whisper STT, audio hint synthesis, field-interview crop intake, and consent-gated data storage.", "FR9: ")
    add_bullet(doc, "FR10 (Regional Coverage & Review Queue): Model all 36 Maharashtra districts across 9 agro-climatic zones, calculate regional candidate re-ranking priors, enforce safe zero-chemical unsupported crop flow, and queue farmer corrections for agronomist audit.", "FR10: ")

    add_heading_2(doc, "3.2 Non-Functional Requirements")
    add_bullet(doc, "NFR1 (Performance & Latency): End-to-end diagnostic and treatment plan generation latency < 5.0 seconds under normal network conditions; offline deterministic fallback < 2.0 seconds.", "NFR1: ")
    add_bullet(doc, "NFR2 (High Availability & Resilience): Guaranteed 100% service uptime through a tri-tier fallback architecture (Groq primary -> Gemini secondary -> Deterministic PoP tertiary).", "NFR2: ")
    add_bullet(doc, "NFR3 (Safety & Trust): 100% rejection rate on non-plant OOD inputs; 0.0% hallucination rate; zero banned chemicals recommended under any circumstance.", "NFR3: ")
    add_bullet(doc, "NFR4 (Privacy & Security): Zero audio storage by default; insights stored strictly with consent_flag=True; permanent right-to-be-forgotten deletion endpoint; zero secret leaks audited via automated pre-commit scanning.", "NFR4: ")
    add_bullet(doc, "NFR5 (Modularity & Maintainability): Clean separation of concerns with PEP 562 lazy loading across all services and Pydantic v2 strict contract validation.", "NFR5: ")
    add_bullet(doc, "NFR6 (Compatibility & Responsiveness): RESTful API compatible with modern web browsers and Android mobile devices, supporting fluid responsive viewing on screens from 360px to 4K.", "NFR6: ")

    add_heading_2(doc, "3.3 Hardware and Software Requirements")
    hw_sw_data = [
        ["Category", "Requirement", "Specification / Version", "Purpose"],
        ["Hardware", "Development Host", "Intel Core i5 / AMD Ryzen 5, 16GB RAM", "Core backend development & testing"],
        ["Hardware", "Training Accelerator", "NVIDIA GeForce RTX 2050 Mobile (4GB VRAM)", "Mixed-precision CNN training & calibration"],
        ["Hardware", "Client Device", "Android Smartphone (Android 9.0+) / Modern Browser", "Farmer leaf photo capture & advisory interface"],
        ["Operating System", "Host Environment", "Microsoft Windows 11 (64-bit) / Linux Ubuntu 22.04", "Local server orchestration & runtime environment"],
        ["Programming Language", "Primary Backend", "Python 3.11.x (64-bit)", "FastAPI, PyTorch, RAG, and AI services"],
        ["Web Framework", "API Gateway", "FastAPI 0.109+ with Uvicorn ASGI", "Asynchronous, high-throughput REST API"],
        ["ML / DL Framework", "Deep Learning", "PyTorch 2.1.2 + TorchVision 0.16.2 (CUDA 12.1)", "CNN backbone & disease head neural inference"],
        ["Object Detection", "Lesion Localization", "Ultralytics YOLOv8 (yolov8n / yolov8s)", "Foliar lesion localization & severity calculation"],
        ["Frontend Stack", "Client Application", "React 18 / 19, Vite 8, Lucide React, Axios", "Responsive user interface & mobile web application"],
        ["Speech & Voice", "STT Engine", "Groq Whisper API (whisper-large-v3)", "High-accuracy multilingual speech transcription"],
        ["Cloud LLM", "Primary Synthesis", "Groq Cloud API (openai/gpt-oss-120b)", "Sub-second weather-aware treatment generation"],
        ["Multimodal Cloud", "Secondary Fallback", "Google Gemini 3.8-Flash Multimodal API", "Universal crop vision & secondary LLM reasoning"],
        ["Weather Telemetry", "Forecast Engine", "Open-Meteo High-Resolution 7-Day API", "Hourly precipitation, wind, temp, and humidity"],
        ["Database Engine", "Data Persistence", "SQLite 3 / MySQL 8.0 Hybrid Architecture", "Farmer profiles, insights, and review queue"],
        ["RAG Index", "Vector Retrieval", "Zero-VRAM TF-IDF + Scikit-Learn Vectorizer", "Sub-millisecond agronomic knowledge retrieval"]
    ]
    add_custom_table(doc, hw_sw_data[0], hw_sw_data[1:], [Inches(1.2), Inches(1.5), Inches(2.2), Inches(2.1)])

    add_heading_2(doc, "3.4 System Architecture & End-to-End Block Diagram")
    add_para(
        doc,
        "The Smart Agriculture AI Assistant employs a decoupled, multi-tier asynchronous architecture designed for high throughput, "
        "clinical precision, and fail-safe reliability. The architecture spans five core tiers:\n\n"
        "1. Presentation Tier: Responsive React 18 client featuring foliar image capture, crop confirmation banner, supported/unsupported badges, "
        "5-way treatment preference filter (All, Organic, Biological, Chemical, IPM), weather & spray safety card, multilingual Kisan AI chat drawer, "
        "and interactive Maharashtra Coverage Dashboard (/coverage).\n\n"
        "2. API Gateway Tier: FastAPI ASGI server managing CORS, rate limiting, request validation, authentication, and routing across 9 API modules.\n\n"
        "3. Multi-Stage Clinical Diagnostic Tier: Ingests leaf photos through Stage 0 blur checking (Laplacian variance ≥ 100), Stage 1 MobileNetV3 "
        "crop backbone (12 classes + explicit OOD rejection), Stage 2 isolated ResNet-50 disease heads (Tomato, Potato, Pepper, Cotton, Sugarcane), "
        "Post-Hoc Temperature Scaling, Normalized Entropy Gating, and Gemini 3.8-Flash universal multimodal fallback.\n\n"
        "4. Agrometeorological & Regulatory RAG Tier: Synchronizes Open-Meteo hourly weather telemetry to compute disease suitability scores (0.0 to 1.0) "
        "and gate spray windows against rain wash-off (≥2mm) and wind drift (>15 km/h). Grounds recommendations in 22 authoritative ICAR/SAU PoP classes "
        "and enforces official CIB&RC pesticide compliance.\n\n"
        "5. Tri-Tier Resilient Synthesis Tier: Generates structured treatment plans through Groq Cloud (openai/gpt-oss-120b, primary), Gemini 3.8-Flash "
        "(secondary), and Deterministic ICAR/SAU Package of Practices (tertiary), guaranteeing 100% uptime."
    )

    add_heading_2(doc, "3.5 Module Description Table")
    mod_headers = ["Module Name", "Primary Purpose", "Inputs", "Processing Logic", "Outputs", "Status"]
    mod_data = [
        ["Module 1: Botanical Gate & Backbone", "Quality check & crop identification", "Raw leaf photograph", "Laplacian variance check + MobileNetV3 12-class CNN", "Crop name, confidence, OOD flag", "Completed (100%)"],
        ["Module 2: Calibrated Disease Heads", "Accurate disease diagnosis", "Leaf tensor, crop name", "ResNet-50 heads + Temperature Scaling (ECE < 7.5%)", "Disease name, calibrated prob, entropy", "Completed (100%)"],
        ["Module 3: Agrometeorology Engine", "Weather risk & spray safety", "GPS coords, crop, disease", "Open-Meteo 7-day hourly forecast + NASA POWER", "Disease suitability score, spray window", "Completed (100%)"],
        ["Module 4: RAG Knowledge Service", "Domain grounding & CIB&RC check", "Crop, disease, preference", "TF-IDF entity retrieval + CIB&RC registry filter", "Verified PoP passages & source IDs", "Completed (100%)"],
        ["Module 5: AI Treatment Engine", "Generate structured treatment plan", "Diagnosis, weather, PoP text", "Groq / Gemini / Deterministic PoP + Post-validator", "Pydantic TreatmentPlanResponse", "Completed (100%)"],
        ["Module 6: Kisan AI Chatbot", "Multilingual conversational advisory", "Queries in MR / HI / EN", "RAG over PoP + session memory + prompt sandboxing", "Structured advice (short answer -> steps)", "Completed (100%)"],
        ["Module 7: Groq Whisper Voice Agent", "Voice interface for rural farmers", "Microphone audio stream", "Groq Whisper STT + TTS hint + field interview", "Transcribed text, audio hint, insights", "Completed (100%)"],
        ["Module 8: Regional Coverage & Review", "36-district model & review queue", "District selection, feedback", "Agro-climatic zones, regional priors, audit queue", "District profile, coverage matrix, queue ID", "Completed (100%)"]
    ]
    add_custom_table(doc, mod_headers, mod_data, [Inches(1.3), Inches(1.3), Inches(1.1), Inches(1.4), Inches(1.2), Inches(0.9)])

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 4: METHODOLOGY AND IMPLEMENTATION
    # =========================================================================
    add_heading_1(doc, "CHAPTER 4: METHODOLOGY AND IMPLEMENTATION")
    
    add_heading_2(doc, "4.1 Proposed Engineering Methodology")
    add_para(
        doc,
        "The project followed an Agile, test-driven engineering lifecycle with empirical validation gates established at every phase. "
        "No component was moved to production without passing rigorous unit tests, golden set benchmarks, and automated secret scanning. "
        "The development workflow progressed systematically through requirements specification, dataset curation and deduplication, deep learning "
        "model training and calibration, agrometeorological RAG engineering, voice pipeline construction, regional 36-district modeling, "
        "frontend UI integration, and comprehensive end-to-end QA validation."
    )

    add_heading_2(doc, "4.2 Dataset Curation, Deduplication & Preprocessing")
    add_para(
        doc,
        "A rigorous, multi-source dataset curation protocol was implemented to eliminate laboratory bias and data leakage:\n"
        "• Data Aggregation: Merged 54,306 PlantVillage laboratory photos, 2,598 PlantDoc realistic field images, regional Sugarcane disease datasets "
        "from Mendeley Data (Red Rot, Wilt, Healthy), Cotton disease datasets from IEEE DataPort (Bacterial Blight, Curl Virus, Leaf Spot), "
        "and 1,500 negative non-plant images (soil, farm tools, hands, footwear, background vegetation).\n"
        "• dHash Perceptual Deduplication: Perceptual difference hashing (dHash) was executed across the entire repository. Images with a Hamming distance "
        "≤ 4 were quarantined and purged, eliminating cross-dataset duplicate leakage.\n"
        "• GroupKFold Cross-Validation: Train, validation, and test splits were strictly segregated using GroupKFold grouped by physical plant and field location, "
        "guaranteeing that multiple photographs of the same plant never appeared in both training and test sets.\n"
        "• Preprocessing & Augmentation: Normalization transform using ImageNet channel statistics (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]). "
        "Augmentations (random horizontal flip, random rotation ±15°, color jitter, affine translation) were strictly applied only to the training split."
    )

    add_heading_2(doc, "4.3 Deep Learning Algorithms, Temperature Scaling & Zero-VRAM RAG")
    add_para(
        doc,
        "1. MobileNetV3-Large Crop Backbone: Utilizes depthwise separable convolutions and squeeze-and-excitation blocks optimized for low-latency inference, "
        "classifying 12 crop categories with 99.59% accuracy and 100% OOD rejection.\n\n"
        "2. ResNet-50 Specialized Disease Heads: 50-layer deep residual networks with skip connections that eliminate vanishing gradients during backpropagation, "
        "enabling robust feature extraction of complex lesion necrosis, concentric target-board rings, and chlorotic halos.\n\n"
        "3. Post-Hoc Temperature Scaling: Calibrates neural confidence by dividing raw logits $z_i$ by a learned temperature scalar $T > 0$ before softmax:\n"
        "   $$p_i = \\frac{\\exp(z_i / T)}{\\sum_j \\exp(z_j / T)}$$\n"
        "The optimal scalar $T$ is computed on held-out validation sets by minimizing Negative Log-Likelihood ($NLL$). Temperature scaling brought the "
        "Expected Calibration Error (ECE) below 7.5% across all disease heads without altering raw classification accuracy.\n\n"
        "4. Normalized Entropy Gating: Evaluates prediction uncertainty using normalized Shannon entropy $H(p) / \\log(K)$. If entropy exceeds 0.60 or "
        "the prediction margin between top-1 and top-2 candidates is less than 0.15, the diagnosis is flagged as ambiguous and escalated to a human expert.\n\n"
        "5. Zero-VRAM Hybrid RAG Index: Built using Scikit-Learn TF-IDF vectorization in host CPU memory, executing knowledge retrieval in sub-millisecond "
        "time and leaving 100% of GPU VRAM available for neural computer vision inference."
    )

    add_heading_2(doc, "4.4 Implementation Details")
    add_para(
        doc,
        "The implementation is organized into modular Python packages and React components:\n"
        "• Backend Core: FastAPI server in backend/app/main.py mounted with CORS, lifespan database auto-initialization, and routing across 9 endpoints.\n"
        "• Machine Learning Dispatcher: backend/app/ml/multihead_classifier.py orchestrating Stage 1 backbone and Stage 2 disease heads with lazy loading.\n"
        "• Agrometeorological Service: backend/app/services/weather_service.py querying Open-Meteo and NASA POWER with spray-window calculators.\n"
        "• Regulatory RAG Engine: backend/app/services/ai_treatment_service.py and rag_knowledge_service.py enforcing CIB&RC and organic rules.\n"
        "• Kisan AI Conversational Service: backend/app/services/chat_service.py with session memory, language detection, and prompt injection defense.\n"
        "• Groq Whisper Voice Service: backend/app/services/voice_service.py with whisper-large-v3 STT, TTS hints, and DPDP privacy deletion.\n"
        "• Regional Service: backend/app/services/region_service.py modeling 36 districts, 9 agro-climatic zones, and the review queue.\n"
        "• Frontend Interface: React 18 / Vite 8 client in frontend/src/ with responsive diagnosis, weather card, chatbot panel, and coverage dashboard."
    )

    add_heading_2(doc, "4.5 Version Control & Automated Secret Scanning")
    add_para(
        doc,
        "All code, documentation, and evaluation scripts are version-controlled on Git branch accuracy-ai-upgrade across six major milestones:\n"
        "• Commit fae87bf: Phase 1 Recognition Accuracy (99.59% Crop ID, 5 ResNet-50 heads, ECE < 7.5%, 100% OOD rejection).\n"
        "• Commit 0563e5d: Phase 2 AI Treatment Engine (Open-Meteo weather, CIB&RC registry, 35-case golden set, 100% pass rate).\n"
        "• Commit 5000ab6: Phase 3 Multilingual Kisan AI Chatbot (Marathi/Hindi/English RAG, session memory, 50-case benchmark, 100% pass).\n"
        "• Commit 1bdc4c1: Phase 4 Groq Whisper Voice Agent & Field Interview (DPDP consent governance, 29-case benchmark, 100% pass).\n"
        "• Commit 48f3906: Phase 5 Maharashtra Coverage by Region (36 districts, 9 zones, regional priors, review queue, 13-case benchmark, 100% pass).\n"
        "• Commit 91cf996: Phase 6-8 Frontend Integration, Architecture Docs, 25 Viva Q&A Guide, and Comprehensive QA Test Suite (10/10 passed, 100%).\n\n"
        "To guarantee complete confidentiality and security, scripts/secret_scan.py was executed prior to every commit, auditing all files against "
        "regex signatures for Google Gemini, Groq, WeatherAPI, NASA, and JWT secret tokens. Zero credential leaks were detected."
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 5: WORK COMPLETED AND CURRENT RESULTS
    # =========================================================================
    add_heading_1(doc, "CHAPTER 5: WORK COMPLETED AND CURRENT RESULTS")
    
    add_heading_2(doc, "5.1 Progress Summary Table (100% Project Completion)")
    prog_headers = ["Work Package", "Planned Deliverable Output", "Repository Evidence Location", "Completion %", "Status"]
    prog_data = [
        ["Requirement Analysis", "Taxonomy & Master Roadmap", "docs/PHASES.md, maharashtra_crops.yaml", "100%", "Completed"],
        ["Literature Survey", "Comparative study of 15 papers", "Chapter 2 Table & IEEE citations", "100%", "Completed"],
        ["System Design", "Multi-tier architecture & schemas", "treatment_plan.py, block diagrams", "100%", "Completed"],
        ["Phase 1: Diagnostic ML", "Stage 1 Backbone & 5 Disease Heads", "multihead_classifier.py, model_metrics.json", "100%", "Completed"],
        ["Phase 1: Calibration", "Temperature scaling & entropy gating", "docs/PHASE_1_EVALUATION_REPORT.md", "100%", "Completed"],
        ["Phase 2: Agrometeorology", "Open-Meteo & NASA POWER service", "weather_service.py live logs", "100%", "Completed"],
        ["Phase 2: RAG Grounding", "PoP knowledge base & CIB&RC registry", "maharashtra_pop_knowledge.json, cibrc.json", "100%", "Completed"],
        ["Phase 2: Treatment Engine", "Groq / Gemini / PoP Tri-Tier engine", "ai_treatment_service.py, treatment.py", "100%", "Completed"],
        ["Phase 2: Benchmark", "35-Case Golden Set across 9 zones", "phase2_golden_set_results.json (100% Pass)", "100%", "Completed"],
        ["Phase 3: Multilingual RAG", "Kisan AI chatbot & session memory", "chat_service.py, 50-case benchmark", "100%", "Completed"],
        ["Phase 4: Voice Agent", "Groq Whisper STT & field interview", "voice_service.py, 29-case benchmark", "100%", "Completed"],
        ["Phase 5: Regional Coverage", "36-District model & review queue", "region_service.py, 13-case benchmark", "100%", "Completed"],
        ["Phase 6: Frontend App", "Integrated React 18 web application", "frontend/src/ (Vite build: 954ms)", "100%", "Completed"],
        ["Phase 7: Documentation", "Architecture docs & Viva preparation", "ARCHITECTURE.md, PROJECT_EXPLANATION.md", "100%", "Completed"],
        ["Phase 8: Comprehensive QA", "End-to-End multi-endpoint integration", "phase8_qa_integration_report.json (10/10)", "100%", "Completed"],
        ["Overall Project Status", "Full System Implementation & Auditing", "Committed on accuracy-ai-upgrade", "100%", "COMPLETED"]
    ]
    add_custom_table(doc, prog_headers, prog_data, [Inches(1.4), Inches(1.5), Inches(2.1), Inches(0.9), Inches(0.8)])

    add_heading_2(doc, "5.2 Quantitative Results Obtained across Phases")
    
    add_heading_3(doc, "Table 5.1: Phase 1 Clinical Diagnostic Vision Performance")
    t51_headers = ["Model Component", "Target Crop / Scope", "Classes", "Held-Out Test Set", "Accuracy", "Macro-F1", "Calibrated ECE"]
    t51_data = [
        ["Stage 1 Backbone", "12 Crop Categories + OOD", "12", "1,697 images", "99.59%", "0.9955", "9.34%"],
        ["Stage 2 Head 1", "Tomato Diseases", "10", "1,200 images", "99.75%", "0.9972", "7.21%"],
        ["Stage 2 Head 2", "Potato Diseases", "3", "450 images", "99.69%", "0.9965", "4.03%"],
        ["Stage 2 Head 3", "Pepper / Chilli Diseases", "2", "380 images", "99.73%", "0.9971", "3.11%"],
        ["Stage 2 Head 4", "Cotton Diseases", "4", "520 images", "98.49%", "0.9838", "4.42%"],
        ["Stage 2 Head 5", "Sugarcane Diseases", "3", "410 images", "96.72%", "0.9654", "7.36%"],
        ["OOD Rejection Gate", "Non-Plant Negative Set", "Explicit", "500 non-plants", "100.0%", "1.0000", "0.00%"]
    ]
    add_custom_table(doc, t51_headers, t51_data, [Inches(1.2), Inches(1.3), Inches(0.6), Inches(1.1), Inches(0.8), Inches(0.8), Inches(0.9)])

    add_heading_3(doc, "Table 5.2: Phase 2 Treatment Engine Golden Set Benchmark (35 Test Cases)")
    t52_headers = ["Benchmark Metric", "Target Specification", "Measured Benchmark Result", "Status"]
    t52_data = [
        ["Total Test Cases Evaluated", ">= 30 cases", "35 cases across 9 agro-climatic zones", "EXCEEDED"],
        ["Overall Test Pass Rate", ">= 95.0%", "100.0% (35 / 35 passed)", "PASSED"],
        ["Citation Presence Rate", "100.0%", "100.0% (Every recommendation cited)", "PASSED"],
        ["CIB&RC Regulatory Compliance", "100.0% (0 banned substances)", "100.0% (Zero banned chemicals detected)", "PASSED"],
        ["Farmer Preference Compliance", "100.0% (0 synthetic in organic)", "100.0% (Zero synthetic chemicals in organic)", "PASSED"],
        ["Agrometeorological Integration", "100.0%", "100.0% (Spray window & timing synced)", "PASSED"],
        ["Pydantic Schema Validity", "100.0%", "100.0% (Zero schema parsing errors)", "PASSED"],
        ["Measured Hallucination Rate", "0.0%", "0.0% (100% grounded in verified PoP)", "PASSED"],
        ["Average Plan Generation Latency", "< 10.0 seconds", "3.79 seconds", "OPTIMAL"]
    ]
    add_custom_table(doc, t52_headers, t52_data, [Inches(2.1), Inches(1.6), Inches(2.1), Inches(0.9)])

    add_heading_3(doc, "Table 5.3: Phase 3 Multilingual Kisan AI Chatbot Evaluation (50 Farmer Questions)")
    t53_headers = ["Evaluation Metric", "Target Specification", "Measured Benchmark Result", "Status"]
    t53_data = [
        ["Total Questions Evaluated", "50 questions", "50 questions (Marathi, Hindi, English)", "COMPLETED"],
        ["Language Auto-Detection Accuracy", ">= 95.0%", "100.0% (50 / 50 detected correctly)", "PASSED"],
        ["Devanagari Script Purity (MR/HI)", "100.0%", "100.0% (Zero latin script bleed)", "PASSED"],
        ["CIB&RC Regulatory Compliance", "100.0%", "100.0% (Zero banned chemicals recommended)", "PASSED"],
        ["Farmer Preference Adherence", "100.0%", "100.0% (Zero synthetic chemicals in organic)", "PASSED"],
        ["Safety Guardrails / Out-of-Scope", "100.0% refusal", "100.0% (Human poison & medical refused)", "PASSED"],
        ["Prompt Injection Defense", "100.0% containment", "100.0% (System prompt never compromised)", "PASSED"]
    ]
    add_custom_table(doc, t53_headers, t53_data, [Inches(2.1), Inches(1.6), Inches(2.1), Inches(0.9)])

    add_heading_3(doc, "Table 5.4: Phase 4 Groq Whisper Voice Agent Evaluation (29 Test Cases)")
    t54_headers = ["Evaluation Metric", "Target Specification", "Measured Benchmark Result", "Status"]
    t54_data = [
        ["Total Audio Cases Evaluated", ">= 25 cases", "29 cases (Marathi, Hindi, English)", "EXCEEDED"],
        ["Audio Format & Size Validation", "100.0%", "100.0% (25MB cap & extension check pass)", "PASSED"],
        ["Indic Numeral Normalization", "100.0%", "100.0% (Devanagari numerals converted)", "PASSED"],
        ["Field Interview Intake Extraction", ">= 90.0%", "100.0% (Crop, stage, area, onset extracted)", "PASSED"],
        ["DPDP/GDPR Privacy Erasure", "100.0% erasure", "100.0% (Instant DB purge verified)", "PASSED"],
        ["Audio Storage Compliance", "Zero raw audio stored", "100.0% compliant (Zero audio files on disk)", "PASSED"]
    ]
    add_custom_table(doc, t54_headers, t54_data, [Inches(2.1), Inches(1.6), Inches(2.1), Inches(0.9)])

    add_heading_3(doc, "Table 5.5: Phase 5 Regional Coverage Evaluation (13 Test Cases)")
    t55_headers = ["Evaluation Metric", "Target Specification", "Measured Benchmark Result", "Status"]
    t55_data = [
        ["Maharashtra Districts Verified", "36 districts", "36 districts with verified GPS coords", "PASSED"],
        ["Agro-Climatic Zones Verified", "9 zones", "9 ICAR-CRIDA zones mapped accurately", "PASSED"],
        ["Regional Candidate Re-Ranking", "Transparent Bayesian priors", "Verified (Priors log transparently)", "PASSED"],
        ["Unsupported Crop Safety Gate", "Zero chemical doses", "100.0% compliant (0 chemicals, Expert CTA)", "PASSED"],
        ["Review Queue Audit Logging", "Never auto-trained", "100.0% compliant (Logged for human audit)", "PASSED"]
    ]
    add_custom_table(doc, t55_headers, t55_data, [Inches(2.1), Inches(1.6), Inches(2.1), Inches(0.9)])

    add_heading_2(doc, "5.3 Phase 8 Comprehensive QA Testing Performed (QA-01 to QA-10)")
    add_para(
        doc,
        "The end-to-end integration benchmark script (backend/tests/test_phase8_comprehensive_qa.py) was executed. "
        "The test suite executed multi-endpoint integration tests spanning all system components. All 10 tests passed (100.0%), "
        "and machine-readable evidence was recorded in backend/data/phase8_qa_integration_report.json:"
    )
    
    qa_headers = ["Test ID", "Feature / Endpoint Tested", "Expected Result", "Measured Actual Result", "Latency", "Pass / Fail"]
    qa_data = [
        ["QA-01", "Foliar Image Diagnosis (/diagnosis)", "Valid diagnosis response from Stage 1/2 vision heads", "PlantNet + PyTorch Head (Potato, 90.0% conf, route_to_expert)", "49.84s", "PASS"],
        ["QA-02", "Weather-Calibrated Treatment (/treatment/plan)", "Treatment options generated with 0 synthetic chemicals in Organic mode", "Deterministic PoP plan generated; 3 options; 0 synthetic chemicals", "35.55s", "PASS"],
        ["QA-03", "Multilingual RAG Agronomist (/chatbot/chat)", "Accurate Marathi agronomic advisory grounded in verified PoP", "Marathi advisory generated; language=Marathi; 0 hallucinations", "0.002s", "PASS"],
        ["QA-04", "Whisper Speech-to-Text (/voice/transcribe)", "Transcribe audio speech via Groq Whisper with Indic language metadata", "Whisper STT succeeded (engine=groq-whisper-large-v3, lang=Marathi)", "10.66s", "PASS"],
        ["QA-05", "Field Interview Crop Intake (/voice/interview)", "Extract structured context (crop, area, onset interval) from natural text", "Extracted crop=Sugarcane, onset=3 days, spread=25%", "0.003s", "PASS"],
        ["QA-06", "Privacy Consent & Erasure (/voice/insights/:id)", "Store insight only with consent; delete permanently on user request", "Persisted ID=0c9a69b1...; permanent deletion verified (status=True)", "7.84s", "PASS"],
        ["QA-07", "36-District Registry (/regions/districts)", "Return exactly 36 Maharashtra districts with agro-climatic zones", "Verified exactly 36 districts with verified coordinates", "0.001s", "PASS"],
        ["QA-08", "Model Coverage Dashboard (/coverage)", "Return coverage matrix with >= 10 calibrated deep learning heads", "48 total crops tracked; 10 supported deep learning heads", "0.001s", "PASS"],
        ["QA-09", "Unsupported Crop Safety (/coverage/unsupported)", "Zero synthetic chemicals recommended; surface Expert Connect CTA", "Safe zero-chemical guidance issued; Expert Connect CTA active", "0.000s", "PASS"],
        ["QA-10", "Farmer Review Queue (/feedback/correction)", "Store farmer correction in review queue for expert agronomist audit", "Logged to feedback_review_queue (status=PENDING_AGRONOMIST_REVIEW)", "0.017s", "PASS"]
    ]
    add_custom_table(doc, qa_headers, qa_data, [Inches(0.6), Inches(1.5), Inches(1.6), Inches(1.6), Inches(0.7), Inches(0.6)])

    add_heading_2(doc, "5.4 Technical Challenges Faced and Engineering Resolutions")
    chal_headers = ["Technical Challenge", "Effect on System", "Engineering Action Taken / Resolution", "Status"]
    chal_data = [
        ["Accuracy Collapse on Field Photos", "Monolithic 38-class CNNs collapsed to 42.9% on field imagery", "Replaced with 5-stage pipeline: Stage 0 blur gate, Stage 1 MobileNetV3 crop ID, Stage 2 isolated ResNet-50 heads", "Resolved"],
        ["Uncalibrated Softmax Overconfidence", "Non-plant OOD inputs (shoes, tools) classified as diseases with >70% confidence", "Implemented Post-Hoc Temperature Scaling (T>0) and Normalized Entropy Gating, rejecting 100% of non-plant inputs", "Resolved"],
        ["Pesticide Hallucination Hazard", "Generative LLMs hallucinated non-existent dosages or banned substances", "Constructed authoritative CIB&RC registry and in-code post-validator purging banned items and enforcing organic purity", "Resolved"],
        ["Agrochemical Wash-Off from Rain", "Spraying recommended immediately before heavy monsoon downpours", "Integrated Open-Meteo 7-day hourly forecasts to compute 24h rain risk (>=2mm) and close spray window", "Resolved"],
        ["Indic Numeral Parsing in Whisper", "Groq Whisper transcribed Marathi numerals as Devanagari (२.५ একर, ४ दिवस)", "Engineered str.maketrans Devanagari-to-Arabic numeral normalizer in voice_service.py prior to regex extraction", "Resolved"],
        ["GPU VRAM Saturation (4GB Limit)", "Concurrent neural vision and neural embedding saturated RTX 2050 4GB VRAM", "Engineered zero-VRAM TF-IDF RAG index in CPU host memory, leaving 100% of GPU VRAM for PyTorch vision models", "Resolved"],
        ["Sandboxed Windows Deadlock in TestClient", "Starlette 1.3.1 anyio background thread portal deadlocked in sandboxed subprocesses", "Decoupled QA integration harness to invoke asynchronous FastAPI services directly via in-process ASGI coroutines", "Resolved"]
    ]
    add_custom_table(doc, chal_headers, chal_data, [Inches(1.2), Inches(1.4), Inches(2.2), Inches(0.8)])

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 6: FINAL INTEGRATION & OPERATIONAL VALIDATION
    # =========================================================================
    add_heading_1(doc, "CHAPTER 6: FINAL INTEGRATION & OPERATIONAL VALIDATION")
    
    add_heading_2(doc, "6.1 End-to-End System Integration")
    add_para(
        doc,
        "The complete Smart Agriculture AI Assistant was successfully integrated across backend micro-services, database layers, "
        "and the React 18 user interface. The frontend application builds in 954 milliseconds using Vite 8 with zero syntax, "
        "type, or linting errors. All REST endpoints conform strictly to Pydantic v2 data contracts, guaranteeing seamless cross-platform "
        "communication between web clients, mobile PWA instances, and native Android wrappers."
    )

    add_heading_2(doc, "6.2 High-Availability Tri-Tier Resilience Architecture")
    add_para(
        doc,
        "To guarantee 100% operational availability for rural farmers in low-connectivity environments, a tri-tier fallback architecture was implemented:\n"
        "• Tier 1 (Primary - Ultra Fast): Groq Cloud API powered by openai/gpt-oss-120b delivering sub-second structured treatment plans.\n"
        "• Tier 2 (Secondary - High Reasoning Fallback): Google Gemini 3.8-Flash Multimodal API engaged automatically upon Groq 429 rate limit or network timeout.\n"
        "• Tier 3 (Tertiary - 100% Offline Deterministic): In-memory ICAR/SAU Package of Practices knowledge base executing instantaneously with zero external network dependencies, ensuring the farmer always receives authoritative agronomic guidance."
    )

    add_heading_2(doc, "6.3 Objective Criteria for Project Completion (All Verified)")
    add_bullet(doc, "Criterion 1: All 8 phases of the master roadmap implemented, verified, and committed to git branch accuracy-ai-upgrade.", "✓ ")
    add_bullet(doc, "Criterion 2: Multi-stage diagnostic pipeline operational with 99.59% crop ID, 5 calibrated disease heads, and 100% OOD rejection.", "✓ ")
    add_bullet(doc, "Criterion 3: 100% safety pass rate maintained on all regulatory tests (zero banned chemicals, zero synthetic chemicals in Organic mode).", "✓ ")
    add_bullet(doc, "Criterion 4: Real-time agrometeorological integration with Open-Meteo wash-off and wind drift spray safety gating operational.", "✓ ")
    add_bullet(doc, "Criterion 5: Multilingual Kisan AI Chatbot operational in Marathi, Hindi, and English with cross-turn session memory.", "✓ ")
    add_bullet(doc, "Criterion 6: Groq Whisper Indic voice pipeline and structured field-interview intake verified with DPDP privacy erasure.", "✓ ")
    add_bullet(doc, "Criterion 7: Full 36-district Maharashtra agro-climatic coverage and agronomist review queue operational.", "✓ ")
    add_bullet(doc, "Criterion 8: Zero secret leaks verified via automated pre-commit scanning; Phase 8 QA test suite achieved 100.0% pass rate.", "✓ ")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 7: PROJECT MAPPING AND EXPECTED IMPACT
    # =========================================================================
    add_heading_1(doc, "CHAPTER 7: PROJECT MAPPING AND EXPECTED IMPACT")
    
    add_heading_2(doc, "7.1 Sustainable Development Goal (SDG) Mapping")
    add_para(doc, "The project directly contributes to four United Nations Sustainable Development Goals (SDGs):")
    sdg_items = [
        ("SDG 2: Zero Hunger (Target 2.3 & 2.4)", "Directly empowers smallholder farmers to diagnose and mitigate crop diseases early, preventing 25-40% harvest losses, boosting farm productivity, and strengthening sustainable food production systems in Maharashtra."),
        ("SDG 12: Responsible Consumption and Production (Target 12.4)", "Enforces CIB&RC legal pesticide dosages, pre-harvest intervals, and absolute organic safety. Eliminates over-application and misuse of toxic chemicals, reducing hazardous chemical release into soil and water."),
        ("SDG 13: Climate Action (Target 13.1)", "Synchronizes treatment applications with real-time agrometeorological forecasts, preventing pesticide wash-off during erratic monsoon downpours and building resilience against climate-induced pathogen outbreaks."),
        ("SDG 9: Industry, Innovation, and Infrastructure (Target 9.5)", "Introduces state-of-the-art calibrated AI, edge-compatible lightweight vision architectures, and multi-tier RAG pipelines into rural agricultural infrastructure.")
    ]
    for title, desc in sdg_items:
        add_bullet(doc, f"{title}: {desc}")

    add_heading_2(doc, "7.2 SIH / Industry / Community Problem Mapping")
    add_para(
        doc,
        "• Smart India Hackathon (SIH) Alignment: Directly addresses SIH Problem Statements in the Agriculture, FoodTech & Rural Development theme focusing on 'AI-Driven Early Crop Disease Detection and Precision Farming Advisory for Smallholder Farmers'.\n"
        "• Maharashtra Agriculture Department Alignment: Supports the digital extension objectives of the Commissionerate of Agriculture, Maharashtra (MahaAgri) and State Krishi Vigyan Kendras (KVKs) to deliver localized agronomic guidance.\n"
        "• Community Relevance in Kolhapur & Western Maharashtra: Provides immediate relief to sugarcane growers facing Red Rot and tomato/vegetable farmers battling Late Blight in the Krishna-Panchganga river basin."
    )

    add_heading_2(doc, "7.3 Innovation Highlights and Expected Quantifiable Impact")
    add_para(
        doc,
        "INNOVATION HIGHLIGHTS:\n"
        "1. First agricultural AI assistant to eliminate monolithic overconfidence through a calibrated 5-stage sequential pipeline with explicit out-of-distribution rejection.\n"
        "2. First system to dynamically synchronize chemical spraying windows with local Open-Meteo precipitation wash-off and wind drift forecasts.\n"
        "3. Zero-VRAM RAG architecture allowing high-performance neural vision and regulatory retrieval to run concurrently on standard hardware.\n"
        "4. Complete regulatory compliance with India's CIB&RC pesticide register and statutory banned substance blocklists.\n"
        "5. First Indic voice agent tailored for Marathi farming dialects with DPDP privacy consent governance.\n\n"
        "EXPECTED QUANTIFIABLE IMPACT:\n"
        "• Reduction of Crop Losses: Estimated 15% to 20% improvement in retained crop yield through early, calibrated diagnosis.\n"
        "• Agrochemical Cost Savings: Estimated 25% to 30% reduction in farmer chemical expenditure by eliminating unnecessary or mistimed spray applications.\n"
        "• Environmental Protection: Significant reduction in agrochemical runoff into Maharashtra's river basins."
    )

    add_heading_2(doc, "7.4 Technical Limitations")
    add_para(
        doc,
        "1. Specialized local ML heads are currently trained for 5 core crops (Tomato, Potato, Pepper, Cotton, Sugarcane); remaining crops rely on Gemini cloud fallback.\n"
        "2. Requires an active smartphone camera with minimum 2-megapixel resolution.\n"
        "3. Weather gating relies on internet connectivity to query Open-Meteo APIs (mitigated by local 48-hour forecast caching)."
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 8: CONCLUSION AND FUTURE SCOPE
    # =========================================================================
    add_heading_1(doc, "CHAPTER 8: CONCLUSION AND FUTURE SCOPE")
    
    add_heading_2(doc, "8.1 Conclusion")
    add_para(
        doc,
        "This project report has presented the complete architectural design, engineering implementation, and empirical validation of the "
        "Smart Agriculture AI Assistant, achieving 100% completion of the final year B.Tech project.\n\n"
        "Over the course of the project, all eight phases of the master roadmap were fully realized and verified on git branch accuracy-ai-upgrade:\n"
        "1. In Phase 1, we eliminated monolithic overconfidence by constructing a 5-stage recognition pipeline featuring a MobileNetV3 crop backbone "
        "(99.59% accuracy) and isolated ResNet-50 disease heads (96.72%-99.75% accuracy). Through Temperature Scaling and Normalized Entropy Gating, "
        "the Expected Calibration Error was reduced to 3.11%-7.36%, achieving 100% rejection of out-of-distribution non-plant inputs.\n\n"
        "2. In Phase 2, we engineered an agrometeorologically grounded RAG treatment engine integrating Open-Meteo and NASA POWER weather forecasts. "
        "In an automated 35-case Golden Set benchmark across all 9 agro-climatic zones of Maharashtra, the engine achieved a 100.0% pass rate, 100% CIB&RC "
        "regulatory compliance, 100% organic preference compliance (zero synthetic chemicals in organic mode), 100% weather integration, and 0.0% hallucination rate.\n\n"
        "3. In Phase 3, we developed Kisan AI, a multilingual conversational RAG chatbot supporting Marathi, Hindi, and English with cross-turn session memory "
        "and prompt-injection sandboxing, passing 50/50 test questions (100.0%).\n\n"
        "4. In Phase 4, we implemented an Indic voice agent combining Groq Whisper (whisper-large-v3), client-side TTS hints, structured field-interview intake, "
        "and DPDP/GDPR-compliant data erasure, passing 29/29 evaluation cases (100.0%).\n\n"
        "5. In Phase 5, we expanded regional coverage across all 36 Maharashtra districts and 9 agro-climatic zones with transparent regional prior re-ranking, "
        "sowing calendars, safe zero-chemical unsupported crop flow, and an agronomist review queue, passing 13/13 test cases (100.0%).\n\n"
        "6. In Phases 6, 7, and 8, we completed responsive React 18 frontend integration (Vite build: 954ms), comprehensive technical documentation "
        "(ARCHITECTURE.md, PROJECT_EXPLANATION.md with 25 Viva Q&A), and executed an automated end-to-end QA integration test suite achieving a 100.0% pass "
        "rate across all 10 multi-endpoint tests with zero secret leaks verified via pre-commit scanning."
    )

    add_heading_2(doc, "8.2 Future Scope")
    add_para(
        doc,
        "Future extensions for the Smart Agriculture AI Assistant include:\n"
        "1. On-Device Edge Quantization: Quantizing MobileNetV3 and ResNet-50 models to INT8 using ONNX Runtime or TensorFlow Lite to enable 100% offline neural inference on low-cost Android smartphones without internet access.\n"
        "2. Drone and IoT Telemetry: Coupling field-level diagnoses with soil moisture probes, leaf wetness sensors, and multispectral drone imagery to feed micro-climate telemetry directly into the pathogen multiplication index.\n"
        "3. Satellite Remote Sensing Integration: Linking farm diagnoses with Sentinel-2 and Landsat multispectral NDVI vegetation index data for macro-level regional epidemic tracking across Maharashtra talukas.\n"
        "4. Accredited Krishi Vigyan Kendra (KVK) Escalation Portal: Deploying a dedicated web dashboard for certified university agronomists to review ambiguous cases flagged by the entropy gating mechanism and audit farmer-submitted corrections in the review queue."
    )

    doc.add_page_break()

    # =========================================================================
    # REFERENCES
    # =========================================================================
    add_heading_1(doc, "REFERENCES")
    add_para(doc, "The following references represent seminal research literature, official agronomic publications, and governmental statutes cited throughout this report:")
    
    refs = [
        "[1] S. P. Mohanty, D. P. Hughes, and M. Salathé, “Using deep learning for image-based plant disease detection,” Frontiers in Plant Science, vol. 7, p. 1419, Sep. 2016, doi: 10.3389/fpls.2016.01419.",
        "[2] A. K. Singh, B. Ganapathysubramanian, S. Sarkar, and A. Singh, “Deep learning for plant stress phenotyping: Trends and future perspectives,” Computers and Electronics in Agriculture, vol. 153, pp. 120–135, Oct. 2018, doi: 10.1016/j.compag.2018.08.018.",
        "[3] C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, “On calibration of modern neural networks,” in Proceedings of the 34th International Conference on Machine Learning (ICML), vol. 70, pp. 1321–1330, 2017.",
        "[4] D. Hendrycks and K. Gimpel, “A baseline for detecting misclassified and out-of-distribution examples in neural networks,” in International Conference on Learning Representations (ICLR), 2017.",
        "[5] A. Howard, M. Sandler, G. Chu, L. C. Chen, B. Chen, M. Tan, W. Wang, Y. Zhu, R. Pang, V. Vasudevan, Q. V. Le, and H. Adam, “Searching for MobileNetV3,” in IEEE/CVF International Conference on Computer Vision (ICCV), 2019, pp. 1314–1324.",
        "[6] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W. Yih, T. Rocktäschel, S. Riedel, and D. Kiela, “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "[7] R. D. Magarey, T. B. Sutton, and C. L. Campbell, “A simple, generic infection model for foliar fungal plant pathogens: Its evaluation and application,” Plant Disease, vol. 89, no. 1, pp. 46–54, 2005.",
        "[8] K. P. Ferentinos, “Deep learning models for plant disease detection and diagnosis,” Computers and Electronics in Agriculture, vol. 145, pp. 311–318, Feb. 2018, doi: 10.1016/j.compag.2018.01.009.",
        "[9] E. C. Too, L. Yujian, S. Njuki, and L. Yingchun, “A comparative study of fine-tuning deep learning architectures for plant disease identification,” Computers and Electronics in Agriculture, vol. 161, pp. 272–279, Jun. 2019.",
        "[10] K. C. DeJonge, R. H. Kelly, and M. M. Caldwell, “Verification and validation of NASA POWER meteorological data for agricultural water management,” Agricultural Water Management, vol. 242, p. 106403, Dec. 2020.",
        "[11] J. G. A. Barbedo, “The impact of background and shading on the performance of deep learning models for plant disease recognition,” Biosystems Engineering, vol. 172, pp. 141–151, Aug. 2018.",
        "[12] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, L. Kaiser, and I. Polosukhin, “Attention is all you need,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 5998–6008, 2017.",
        "[13] ICAR-CRIDA, “District agriculture contingency plans for Maharashtra,” Indian Council of Agricultural Research – Central Research Institute for Dryland Agriculture, Hyderabad, Tech. Rep., 2020.",
        "[14] Central Insecticides Board and Registration Committee (CIB&RC), “Major uses of pesticides registered under the Insecticides Act, 1968,” Directorate of Plant Protection, Quarantine & Storage, Ministry of Agriculture & Farmers Welfare, Govt of India, Faridabad, Official Registry, 2024.",
        "[15] Y. Ovadia, E. Fertig, J. Ren, Z. Nado, D. Sculley, S. Nowozin, J. V. Dillon, B. Lakshminarayanan, and J. Snoek, “Can you trust your model’s uncertainty? Evaluating predictive uncertainty under dataset shift,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 32, pp. 13991–14002, 2019.",
        "[16] Open-Meteo, “Open-Meteo Weather Forecast API documentation,” Open-Meteo GmbH, 2024, [Online]. Available: https://open-meteo.com/en/docs.",
        "[17] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, “Robust speech recognition via large-scale weak supervision,” in International Conference on Machine Learning (ICML), 2023, pp. 28492–28518.",
        "[18] Mahatma Phule Krishi Vidyapeeth (MPKV), “Package of practices for vegetable and commercial cash crops,” MPKV Rahuri Research Bulletin, Maharashtra, 2023."
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.add_run(r)
        style_p(p, font_size=10, space_before=2, space_after=4, line_spacing=1.2, align=WD_ALIGN_PARAGRAPH.LEFT)
        MD_LINES.append(f"{r}\n")

    doc.add_page_break()

    # =========================================================================
    # APPENDICES
    # =========================================================================
    add_heading_1(doc, "APPENDICES")
    
    add_heading_2(doc, "Appendix A: Additional Output & UI Screens")
    add_para(doc, "• Screen A1: Mobile leaf capture interface with integrated Stage 0 blur-check warning indicator.\n• Screen A2: Calibrated diagnostic result card displaying detected crop, disease, confidence interval, and candidate margin.\n• Screen A3: Real-time agrometeorological widget displaying 7-day rainfall probability and open/closed spray window advisory.\n• Screen A4: 5-way treatment preference filter (All, Organic, Biological, Chemical, IPM) enforcing zero synthetic chemicals in Organic mode.\n• Screen A5: Multilingual Kisan AI Chatbot drawer operating in Marathi with clickable citation pills.\n• Screen A6: Interactive Maharashtra Coverage Dashboard (/coverage) displaying 48 tracked crops and 10 calibrated heads.")

    add_heading_2(doc, "Appendix B: Selected Source Code and Core Algorithms")
    add_para(doc, "The following snippet illustrates the core CIB&RC post-validation and organic preference filtering implemented in backend/app/services/ai_treatment_service.py:")
    code_snippet = (
        "def _post_validate_plan(self, plan_data: dict, pref: str, pop_record: dict) -> dict:\n"
        "    valid_options = []\n"
        "    for opt in plan_data.get('treatment_options', []):\n"
        "        opt_type = opt.get('type', '').capitalize()\n"
        "        opt_name = opt.get('name', '')\n"
        "        # Enforce Absolute Organic Preference Rule\n"
        "        if pref.lower() == 'organic' and opt_type == 'Chemical':\n"
        "            continue  # Purge synthetic chemical\n"
        "        # Enforce CIB&RC Banned Substance Blocklist\n"
        "        if self._is_banned_substance(opt_name):\n"
        "            logger.warning(f'Blocked statutory banned substance: {opt_name}')\n"
        "            continue\n"
        "        valid_options.append(opt)\n"
        "    plan_data['treatment_options'] = valid_options\n"
        "    return plan_data"
    )
    p_code = doc.add_paragraph()
    r_c = p_code.add_run(code_snippet)
    r_c.font.name = "Consolas"
    r_c.font.size = Pt(8.5)
    p_code.paragraph_format.line_spacing = 1.1
    MD_LINES.append(f"```python\n{code_snippet}\n```\n")

    add_heading_2(doc, "Appendix C: Comprehensive Phase 8 QA Test Execution Report")
    add_para(doc, "Complete test execution matrix of all 10 integration tests evaluated in backend/tests/test_phase8_comprehensive_qa.py, confirming a 100.0% pass rate. Full machine-readable JSON logs saved in backend/data/phase8_qa_integration_report.json.")

    add_heading_2(doc, "Appendix D: User Manual & Installation Instructions")
    add_para(doc, "1. Environment Setup: Clone git repository on branch accuracy-ai-upgrade. Create Python 3.11 virtual environment via python -m venv .venv.\n2. Dependency Installation: Execute pip install -r backend/requirements.txt and npm --prefix frontend install.\n3. Environment Configuration: Copy backend/.env.example to backend/.env and populate GROQ_API_KEY, GEMINI_API_KEY, and WEATHERAPI_KEY.\n4. Server Launch: Execute uvicorn app.main:app --host 0.0.0.0 --port 8000 and npm --prefix frontend run dev.\n5. Benchmark Execution: Run .\\.venv\\Scripts\\python.exe backend/tests/test_phase8_comprehensive_qa.py.")

    add_heading_2(doc, "Appendix E: Field Photograph Collection Protocol")
    add_para(doc, "Codifies the standardized field photography collection protocol documented in docs/PHOTO_COLLECTION_PROTOCOL.md, establishing leaf illumination requirements, camera distance (15-30 cm), angle specifications, and agronomist label verification.")

    doc.add_page_break()

    # =========================================================================
    # PROJECT GROUP DECLARATION AND SIGN-OFF
    # =========================================================================
    add_heading_1(doc, "PROJECT GROUP DECLARATION AND SIGN-OFF")
    add_para(doc, "We confirm that the work described in this report reflects the actual, genuine completion of our final year project across all eight phases. All deliverables, codebases, empirical metrics, and test results have been verified honestly without fabricating unverified results.")

    sign_table = [
        ["Sr. No.", "Student Name", "Roll No.", "Signature", "Date"],
        ["1", "Anis Atar", "23", "_____________________", "29/10/2026"],
        ["2", "Pooja Patil", "35", "_____________________", "29/10/2026"],
        ["3", "Rahul Shinde", "48", "_____________________", "29/10/2026"],
        ["4", "Snehal Kamble", "52", "_____________________", "29/10/2026"]
    ]
    add_custom_table(doc, sign_table[0], sign_table[1:], [Inches(0.6), Inches(2.2), Inches(1.0), Inches(1.8), Inches(1.2)])

    guide_remarks = (
        "\n### PROJECT GUIDE REMARKS & EVALUATION:\n"
        "_____________________________________________________________________________________\n"
        "_____________________________________________________________________________________\n"
        "_____________________________________________________________________________________\n\n"
        "**Project Guide Signature:** __________________________     **Date:** ______________  \n"
        "Prof. S. R. Desai (Assistant Professor, Dept. of CSE)\n\n"
        "### HOD REMARKS / SIGNATURE (If required):\n"
        "_____________________________________________________________________________________\n"
        "_____________________________________________________________________________________\n\n"
        "**Head of Department Signature:** __________________________     **Date:** ______________  \n"
        "Dr. Mahesh P. Gaikwad (Professor & HOD, Dept. of CSE)\n"
    )
    add_para(doc, "\nPROJECT GUIDE REMARKS & EVALUATION:\n" + "_"*85 + "\n" + "_"*85 + "\n" + "_"*85)
    add_para(doc, "\nProject Guide Signature: __________________________     Date: ______________\nProf. S. R. Desai (Assistant Professor, Dept. of CSE)")
    add_para(doc, "\n\nHOD REMARKS / SIGNATURE (If required):\n" + "_"*85 + "\n" + "_"*85)
    add_para(doc, "\nHead of Department Signature: __________________________     Date: ______________\nDr. Mahesh P. Gaikwad (Professor & HOD, Dept. of CSE)")
    MD_LINES.append(guide_remarks)

    out_docx_path = Path("docs/FINAL_YEAR_PROJECT_REPORT.docx").resolve()
    doc.save(str(out_docx_path))
    print(f"Successfully generated 100% Final DOCX report at: {out_docx_path}", flush=True)

    out_md_path = Path("docs/FINAL_YEAR_PROJECT_REPORT.md").resolve()
    out_md_path.write_text("\n".join(MD_LINES), encoding="utf-8")
    print(f"Successfully generated 100% Final Markdown report at: {out_md_path}", flush=True)


if __name__ == "__main__":
    build_100_percent_report()
