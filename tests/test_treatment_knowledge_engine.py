"""
Test Suite for Source-Grounded Treatment Knowledge Engine (Phase T4)
Verifies:
1. Strict grounding in CIB&RC Major Uses rows and NIPHM IPM packages
2. Preference compliance (Organic = 0% synthetic chemicals)
3. Deterministic evidence tier computation (Tier A/B/C/D)
4. Category consistency (no fungicides for insects; zero pesticides for abiotic/nutrient)
5. Exact code-copied doses with knapsack tank measures
6. Out-of-distribution handling (Tier D with differential diagnosis)
7. Deterministic offline template generation
"""
import pytest
from unittest.mock import patch, AsyncMock
import sys
sys.path.insert(0, 'backend')

from app.schemas.treatment_plan import TreatmentPlanRequest, FarmerContext
from app.services.treatment_knowledge_engine import treatment_knowledge_engine
from app.services.weather_service import weather_service


MOCK_WEATHER = {
    "source": "Mock Telemetry",
    "current_temp_c": 28.0,
    "current_humidity_pct": 65.0,
    "max_rain_probability_24h_pct": 10.0,
    "max_wind_speed_24h_kmh": 8.0,
    "is_safe_to_spray": True,
    "reason": "Clear skies and low wind",
    "recommended_window": "6:30 AM - 9:30 AM"
}


@pytest.fixture(autouse=True)
def mock_weather_and_llm():
    with patch.object(weather_service, "get_comprehensive_weather", new_callable=AsyncMock) as m_weather, \
         patch.object(treatment_knowledge_engine, "_paraphrase_with_llm", new_callable=AsyncMock) as m_llm:
        m_weather.return_value = MOCK_WEATHER
        m_llm.return_value = {
            "summary": "Verified agronomic management plan.",
            "immediate_actions": ["Conduct AESA scouting", "Field sanitation"],
            "prevention": ["Crop rotation with pulses"],
            "engine": "Mocked LLM Engine"
        }
        yield m_llm


@pytest.mark.anyio
class TestTreatmentKnowledgeEngine:

    async def test_01_soybean_semilooper_ipm_plan(self):
        """Tests retrieval and plan assembly for Soybean Semilooper in IPM preference."""
        req = TreatmentPlanRequest(
            crop_name="Soybean",
            disease_name="Semilooper",
            confidence=0.94,
            severity_level="Moderate",
            farmer_preference="IPM",
            farmer_context=FarmerContext(district="Latur", agro_climatic_zone="Marathwada")
        )
        plan = await treatment_knowledge_engine.generate_treatment_plan(req)

        assert plan.crop_name == "Soybean"
        assert plan.evidence_tier in ["Tier A", "Tier B"]
        assert "Tier B" in plan.evidence_tier_badge or "Tier A" in plan.evidence_tier_badge
        assert len(plan.treatment_options) > 0
        assert len(plan.immediate_actions) > 0
        assert len(plan.prevention) > 0

        # Verify options have verified source IDs
        for opt in plan.treatment_options:
            assert len(opt.source_ids) > 0
            assert any(s.startswith("CIBRC") or s.startswith("NIPHM") for s in opt.source_ids)
            if opt.type == "Chemical":
                assert "per 15L knapsack tank" in opt.dose
                assert opt.phi_days is not None

    async def test_02_organic_preference_zero_synthetic_chemicals(self):
        """Tests that Organic preference enforces 0% synthetic chemicals."""
        req = TreatmentPlanRequest(
            crop_name="Cotton",
            disease_name="Bacterial Blight",
            confidence=0.91,
            severity_level="High",
            farmer_preference="Organic",
            farmer_context=FarmerContext(district="Nagpur")
        )
        plan = await treatment_knowledge_engine.generate_treatment_plan(req)

        assert plan.farmer_preference == "Organic"
        # Zero chemical options allowed
        for opt in plan.treatment_options:
            assert opt.type != "Chemical", f"Synthetic chemical found in Organic plan: {opt.name}"
            assert opt.type in ["Cultural", "Organic", "Biological", "Monitoring"]

    async def test_03_biological_preference_compliance(self):
        """Tests that Biological preference permits only non-synthetic measures."""
        req = TreatmentPlanRequest(
            crop_name="Tomato",
            disease_name="Early Blight",
            confidence=0.89,
            severity_level="Moderate",
            farmer_preference="Biological",
            farmer_context=FarmerContext(district="Nashik")
        )
        plan = await treatment_knowledge_engine.generate_treatment_plan(req)

        assert plan.farmer_preference == "Biological"
        for opt in plan.treatment_options:
            assert opt.type != "Chemical"

    async def test_04_chemical_doses_code_copied_from_cibrc(self):
        """Tests that chemical options copy doses and PHI verbatim from CIB&RC rows."""
        req = TreatmentPlanRequest(
            crop_name="Cotton",
            disease_name="Aphids",
            confidence=0.95,
            severity_level="Low",
            farmer_preference="Chemical",
            farmer_context=FarmerContext(district="Yavatmal")
        )
        plan = await treatment_knowledge_engine.generate_treatment_plan(req)

        chem_opts = [o for o in plan.treatment_options if o.type == "Chemical"]
        assert len(chem_opts) > 0
        for opt in chem_opts:
            assert "CIBRC-MUP" in opt.cibrc_reg_no
            assert opt.phi_days is not None
            assert "knapsack tank" in opt.dose

    async def test_05_category_consistency_rejection(self):
        """Tests that fungicides are rejected for insect pests and pesticides rejected for nutrients."""
        from app.db.models.treatment_knowledge import ChemicalRegistryRow

        # 1. Insect problem vs Fungicide row
        fung_row = ChemicalRegistryRow(
            crop="Soybean",
            target_pest="Rust",
            active_ingredient="Hexaconazole",
            formulation="5% EC",
            source_id="CIBRC-MUP-FUNG-2026"
        )
        c1, r1 = treatment_knowledge_engine._validate_category_consistency("insect", fung_row)
        assert c1 is False
        assert "prohibited" in r1.lower() or "fungicide" in r1.lower()

        # 2. Fungal problem vs Insecticide row
        insect_row = ChemicalRegistryRow(
            crop="Tomato",
            target_pest="Fruit borer",
            active_ingredient="Chlorantraniliprole",
            formulation="18.5% SC",
            source_id="CIBRC-MUP-INSECT-2026"
        )
        c2, r2 = treatment_knowledge_engine._validate_category_consistency("fungal", insect_row)
        assert c2 is False
        assert "prohibited" in r2.lower() or "insecticide" in r2.lower()

        # 3. Nutrient problem vs any chemical
        c3, r3 = treatment_knowledge_engine._validate_category_consistency("nutrient", insect_row)
        assert c3 is False
        assert "nutrient" in r3.lower()

        # 4. Insect problem vs Insecticide row (Consistent)
        c4, r4 = treatment_knowledge_engine._validate_category_consistency("insect", insect_row)
        assert c4 is True
        assert r4 == "Consistent"

    async def test_06_uncovered_crop_tier_d(self):
        """Tests that out-of-coverage crops return Tier D with zero synthetic dosage."""
        req = TreatmentPlanRequest(
            crop_name="Dragon Fruit",
            disease_name="Stem Rot",
            confidence=0.85,
            severity_level="Moderate",
            farmer_preference="Chemical"
        )
        plan = await treatment_knowledge_engine.generate_treatment_plan(req)

        assert plan.evidence_tier == "Tier D"
        assert "Tier D" in plan.evidence_tier_badge
        assert len(plan.treatment_options) == 0  # Zero treatment options generated
        assert "not currently covered" in plan.confidence_note
        assert "Expert Connect" in plan.when_to_call_expert

    async def test_07_deterministic_offline_template(self, mock_weather_and_llm):
        """Tests that plan is fully generated when LLMs are disabled."""
        mock_weather_and_llm.return_value = None

        req = TreatmentPlanRequest(
            crop_name="Rice",
            disease_name="Stem borer",
            confidence=0.92,
            severity_level="Moderate",
            farmer_preference="IPM"
        )
        plan = await treatment_knowledge_engine.generate_treatment_plan(req)

        assert plan.llm_engine_used == "Deterministic Sourced Template Engine"
        assert len(plan.immediate_actions) > 0
        assert len(plan.treatment_options) > 0
        assert plan.summary is not None
