from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


class Crop(Base):
    __tablename__ = "crop"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    scientific_name = Column(String(150), nullable=True)
    description = Column(Text, nullable=True)

    # Relationships
    diseases = relationship("Disease", back_populates="crop", cascade="all, delete-orphan")


class Disease(Base):
    __tablename__ = "disease"

    id = Column(Integer, primary_key=True, index=True)
    crop_id = Column(Integer, ForeignKey("crop.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False, index=True)
    pathogen = Column(String(150), nullable=True)
    symptoms = Column(Text, nullable=True)

    # Relationships
    crop = relationship("Crop", back_populates="diseases")
    management_options = relationship("ManagementOption", back_populates="disease", cascade="all, delete-orphan")


class ManagementOption(Base):
    __tablename__ = "management_option"

    id = Column(Integer, primary_key=True, index=True)
    disease_id = Column(Integer, ForeignKey("disease.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(50), nullable=False)  # Biological, Organic, Conventional Chemical, Cultural
    title = Column(String(255), nullable=False)
    active_ingredient_or_method = Column(Text, nullable=False)
    dosage_and_application = Column(Text, nullable=True)
    timing_guidelines = Column(Text, nullable=True)
    safety_interval_days = Column(Integer, default=0, nullable=False)

    # Relationships
    disease = relationship("Disease", back_populates="management_options")
    evidence_metadata = relationship("EvidenceMetadata", back_populates="management_option", uselist=False, cascade="all, delete-orphan")
    products = relationship("Product", back_populates="management_option")


class EvidenceMetadata(Base):
    __tablename__ = "evidence_metadata"

    id = Column(Integer, primary_key=True, index=True)
    management_option_id = Column(Integer, ForeignKey("management_option.id", ondelete="CASCADE"), unique=True, nullable=False)
    source_type = Column(String(150), nullable=False)  # ICAR Trial, CIBRC Standard, Extension Advisory
    citation = Column(Text, nullable=False)
    trial_count = Column(Integer, default=1, nullable=False)
    efficacy_rate_pct = Column(Float, nullable=False)
    confidence_grade = Column(String(20), nullable=False)  # Grade A, Grade B, Grade C

    # Relationships
    management_option = relationship("ManagementOption", back_populates="evidence_metadata")
