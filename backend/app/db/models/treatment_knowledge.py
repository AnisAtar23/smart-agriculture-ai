"""
SQLAlchemy Models for Source-Grounded Treatment Knowledge Engine
Defines:
1. Source: Authoritative official document provenance (CIB&RC, NIPHM, SAU, ICAR)
2. Problem: Comprehensive crop pathology, entomology, disorder, and weed entity
3. ManagementItem: Granular management actions with exact quotes (max 25 words), review state, and validity
4. ChemicalRegistryRow: CIB&RC Major Uses rows (Exclusive source of synthetic chemical dosages)
5. Threshold: Economic Threshold Levels (ETL) and scouting triggers with source citations
"""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import relationship
from app.db.base import Base


class Source(Base):
    """
    Authoritative Source Registry:
    Tracks publisher, official URL, as-on date, terms of use / license,
    cryptographic SHA-256 hash, and local external file path.
    """
    __tablename__ = "source"

    id = Column(String(100), primary_key=True)  # e.g. "CIBRC-MUP-INSECT-2026", "NIPHM-IPM-SOYBEAN"
    name = Column(String(255), nullable=False)
    short_name = Column(String(150), nullable=True)
    publisher = Column(String(255), nullable=False)
    url = Column(Text, nullable=False)
    asof_date = Column(String(50), nullable=True)
    license = Column(String(200), nullable=False)
    hash = Column(String(64), nullable=False)  # SHA-256 checksum
    downloaded_on = Column(DateTime, nullable=True)
    total_pages = Column(Integer, nullable=True)
    raw_file_location = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    problems = relationship("Problem", back_populates="source")
    management_items = relationship("ManagementItem", back_populates="source")
    chemical_rows = relationship("ChemicalRegistryRow", back_populates="source")
    thresholds = relationship("Threshold", back_populates="source")


class Problem(Base):
    """
    Comprehensive Crop Problem Entity:
    Covers fungal, bacterial, viral diseases, insect pests, mites, nematodes,
    nutrient deficiencies, abiotic disorders, and weeds.
    """
    __tablename__ = "problem"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    crop_id = Column(Integer, ForeignKey("crop.id", ondelete="CASCADE"), nullable=False, index=True)
    name_en = Column(String(150), nullable=False, index=True)
    name_mr = Column(String(150), nullable=True, index=True)
    name_hi = Column(String(150), nullable=True)
    scientific_name = Column(String(150), nullable=True, index=True)
    category = Column(String(50), nullable=False, index=True)  # fungal, bacterial, viral, insect, mite, nematode, nutrient, abiotic, weed, healthy
    symptoms = Column(Text, nullable=True)
    differential_ids = Column(Text, nullable=True)  # JSON-encoded array of related problem IDs
    favorable_conditions = Column(Text, nullable=True)  # Weather triggers (temperature, humidity, rainfall)
    source_id = Column(String(100), ForeignKey("source.id"), nullable=False, index=True)
    version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    crop = relationship("Crop")
    source = relationship("Source", back_populates="problems")
    management_items = relationship("ManagementItem", back_populates="problem", cascade="all, delete-orphan")
    thresholds = relationship("Threshold", back_populates="problem", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_problem_crop_category", "crop_id", "category"),
    )


class ManagementItem(Base):
    """
    Sourced Management Advice Item:
    Enforces that every cultural, mechanical, biological, organic, monitoring,
    resistance management, or safety item has an exact short quote (<= 25 words)
    from a verified source document and page.
    """
    __tablename__ = "management_item"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    problem_id = Column(Integer, ForeignKey("problem.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(50), nullable=False, index=True)  # cultural, mechanical, biological, organic, monitoring, resistance_management, safety
    text = Column(Text, nullable=False)
    stage = Column(String(100), nullable=True)  # sowing, seedling, vegetative, flowering, podding, maturity, storage
    source_id = Column(String(100), ForeignKey("source.id"), nullable=False, index=True)
    page = Column(Integer, nullable=True)
    quote = Column(String(500), nullable=False)  # Max 25 words exact quote from source text
    review_status = Column(String(50), default="needs_review", nullable=False, index=True)  # needs_review, approved, rejected, deprecated
    reviewed_by = Column(String(150), nullable=True)
    reviewed_on = Column(DateTime, nullable=True)
    valid_until = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    problem = relationship("Problem", back_populates="management_items")
    source = relationship("Source", back_populates="management_items")

    __table_args__ = (
        Index("ix_management_problem_type", "problem_id", "type"),
        Index("ix_management_status_expiry", "review_status", "valid_until"),
    )


class ChemicalRegistryRow(Base):
    """
    Statutory CIB&RC Major Uses Registry Row:
    The EXCLUSIVE authoritative source for chemical doses, formulations, dilutions,
    and Pre-Harvest Intervals (PHI).
    """
    __tablename__ = "chemical_registry_row"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    crop = Column(String(100), nullable=False, index=True)
    target_pest = Column(String(200), nullable=False, index=True)
    active_ingredient = Column(String(200), nullable=False, index=True)
    formulation = Column(String(100), nullable=False)
    dose_ai_g_per_ha = Column(Float, nullable=True)
    dose_formulation_per_ha = Column(Float, nullable=True)
    unit = Column(String(50), nullable=False)  # g/ha, kg/ha, ml/ha, l/ha
    dilution_l_per_ha = Column(Float, nullable=True)  # Water volume in L/ha
    dose_per_liter = Column(Float, nullable=True)  # Standardized concentration (g/L or ml/L)
    dose_per_liter_unit = Column(String(20), nullable=True)  # "g/L" or "ml/L"
    phi_days = Column(Integer, nullable=True)  # Statutory Pre-Harvest Interval
    method = Column(String(100), nullable=True)  # Foliar spray, seed treatment, soil drench
    banned_flag = Column(Boolean, default=False, nullable=False, index=True)
    restricted_flag = Column(Boolean, default=False, nullable=False, index=True)
    restriction_details = Column(Text, nullable=True)
    source_id = Column(String(100), ForeignKey("source.id"), nullable=False, index=True)
    source_asof_date = Column(String(50), nullable=True)
    page = Column(Integer, nullable=True)
    quote = Column(String(500), nullable=True)
    valid_until = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    source = relationship("Source", back_populates="chemical_rows")

    __table_args__ = (
        Index("ix_chem_reg_crop_pest", "crop", "target_pest"),
        Index("ix_chem_reg_active_ingredient", "active_ingredient"),
        Index("ix_chem_reg_status_flags", "banned_flag", "restricted_flag"),
    )


class Threshold(Base):
    """
    Economic Threshold Level (ETL) Entity:
    Grounds pest scouting triggers and action thresholds directly in NIPHM IPM packages.
    """
    __tablename__ = "threshold"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    problem_id = Column(Integer, ForeignKey("problem.id", ondelete="CASCADE"), nullable=False, index=True)
    crop = Column(String(100), nullable=False, index=True)
    pest_name = Column(String(150), nullable=False)
    etl_value = Column(Float, nullable=False)
    unit = Column(String(100), nullable=False)  # larvae/meter row, % damaged leaves, moths/trap/night
    sampling_method = Column(Text, nullable=True)  # AESA scouting methodology
    action_trigger = Column(Text, nullable=False)  # Specific action to initiate
    source_id = Column(String(100), ForeignKey("source.id"), nullable=False, index=True)
    page = Column(Integer, nullable=True)
    quote = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    problem = relationship("Problem", back_populates="thresholds")
    source = relationship("Source", back_populates="thresholds")

    __table_args__ = (
        Index("ix_threshold_crop_pest", "crop", "pest_name"),
    )

