import pytest
from app.services.agronomic_translation_service import AgronomicTranslationService


@pytest.fixture
def translator():
    return AgronomicTranslationService()


def test_token_masking_preserves_numbers_and_units(translator):
    text = "Spray 1.5 ml/L of water with dilution of 500 L/ha and waiting period of 15 days."
    masked, token_map = translator.mask_protected_tokens(text)
    
    # Ensure raw numbers and units are replaced by tokens
    assert "1.5 ml/L" not in masked
    assert "500 L/ha" not in masked
    assert "15 days" not in masked
    
    # Ensure unmasking restores them exactly
    restored = translator.unmask_protected_tokens(masked, token_map)
    assert restored == text


def test_formulations_preserved(translator):
    text = "Apply Chlorantraniliprole 18.5% SC @ 0.3 ml/L or Mancozeb 75% WP @ 2.0 g/L."
    marathi_trans = translator.translate_text_deterministic(text, target_lang="mr")
    
    # Formulations, percentages and exact doses MUST be preserved verbatim
    assert "18.5% SC" in marathi_trans
    assert "0.3 ml/L" in marathi_trans
    assert "75% WP" in marathi_trans
    assert "2.0 g/L" in marathi_trans


def test_glossary_translation_marathi(translator):
    text = "Cotton crop infected by Pink bollworm and Aphids."
    marathi_trans = translator.translate_text_deterministic(text, target_lang="mr")
    
    # Cotton -> कापूस, Pink bollworm -> गुलाबी बोंडअळी, Aphids -> मावा
    assert "कापूस" in marathi_trans
    assert "गुलाबी बोंडअळी" in marathi_trans
    assert "मावा" in marathi_trans


def test_glossary_translation_hindi(translator):
    text = "Soybean crop damaged by Semilooper."
    hindi_trans = translator.translate_text_deterministic(text, target_lang="hi")
    
    # Soybean -> सोयाबीन, Semilooper -> सेमीलूपर
    assert "सोयाबीन" in hindi_trans
    assert "सेमीलूपर" in hindi_trans


def test_treatment_plan_translation(translator):
    sample_plan = {
        "crop_name": "Cotton",
        "disease_name": "Pink bollworm",
        "evidence_tier": "B",
        "evidence_tier_badge": "Tier B - Source-Backed",
        "summary": "Cotton pest Pink bollworm detected.",
        "immediate_action": "Spray recommended insecticide.",
        "cultural_actions": [
            "Install pheromone traps",
            "Deep summer ploughing"
        ],
        "chemical_options": [
            {
                "active_ingredient": "Chlorantraniliprole",
                "formulation": "18.5% SC",
                "farmer_dose": "0.3 ml/L of water",
                "waiting_period_days": 15,
                "safety_precaution": "Wear protective gear during spray"
            }
        ]
    }

    mr_plan = translator.translate_treatment_plan(sample_plan, target_lang="mr")
    
    assert mr_plan["is_machine_translated"] is True
    assert "मशीन-अनुवादित" in mr_plan["translation_badge"]
    assert "टीप:" in mr_plan["translation_disclaimer"]
    assert "कापूस" in mr_plan["summary"]
    assert "कामगंध सापळे लावा" in mr_plan["cultural_actions"][0]
    assert "0.3 ml/L" in mr_plan["chemical_options"][0]["farmer_dose"]
    assert mr_plan["chemical_options"][0]["waiting_period_days"] == 15
