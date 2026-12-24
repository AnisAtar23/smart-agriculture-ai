#!/usr/bin/env python3
"""
Idempotent SQLite -> PostgreSQL Data Migration Script.
Copies Treatment Knowledge Engine rows (chemical_registry_row, management_item, threshold)
and curated sample feedback/insights from local backend/smart_agriculture_dev.db
into the configured PostgreSQL DATABASE_URL.

Usage (PowerShell):
    $env:DATABASE_URL="postgresql://..."
    python scripts/migrate_sqlite_to_postgres.py
"""

import os
import sys
import logging
from typing import Dict, Tuple

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Ensure backend directory is on sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.core.config import settings
from app.db.base import Base
import app.db.models  # noqa: F401
from app.db.models.knowledge import Crop
from app.db.models.treatment_knowledge import (
    Source,
    Problem,
    ManagementItem,
    ChemicalRegistryRow,
    Threshold,
)
from app.db.models.insight import FarmerInsight
from app.db.models.review_queue import ReviewQueueItem

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("migrate_sqlite_to_postgres")


def _build_problem_lookup(session) -> Dict[Tuple[str, str], int]:
    """Maps (crop_name_lower, problem_name_en_lower) -> problem.id."""
    rows = (
        session.query(Problem.id, Crop.name, Problem.name_en)
        .join(Crop, Problem.crop_id == Crop.id)
        .all()
    )
    return {(c_name.strip().lower(), p_name.strip().lower()): pid for pid, c_name, p_name in rows}


def _reset_pg_sequence(session, table_name: str) -> None:
    """Synchronizes PostgreSQL serial sequence after explicit or bulk inserts."""
    if session.bind.dialect.name != "postgresql":
        return
    session.execute(
        text(
            f"SELECT setval(pg_get_serial_sequence('{table_name}', 'id'), "
            f"COALESCE((SELECT MAX(id) FROM {table_name}), 1), true)"
        )
    )


def migrate(source_sqlite_path: str = "backend/smart_agriculture_dev.db", target_uri: str = None) -> Dict[str, int]:
    abs_sqlite = os.path.abspath(os.path.join(ROOT_DIR, source_sqlite_path)) if not os.path.isabs(source_sqlite_path) else source_sqlite_path
    if not os.path.exists(abs_sqlite):
        raise FileNotFoundError(f"Source SQLite database not found: {abs_sqlite}")

    dst_uri = target_uri or settings.sqlalchemy_database_uri
    if dst_uri.startswith("postgres://"):
        dst_uri = "postgresql+psycopg2://" + dst_uri[len("postgres://"):]
    elif dst_uri.startswith("postgresql://"):
        dst_uri = "postgresql+psycopg2://" + dst_uri[len("postgresql://"):]

    src_engine = create_engine(f"sqlite:///{abs_sqlite}", connect_args={"check_same_thread": False})
    dst_engine = create_engine(dst_uri, pool_pre_ping=True)

    # Ensure target tables exist
    Base.metadata.create_all(bind=dst_engine)

    SrcSession = sessionmaker(bind=src_engine)
    DstSession = sessionmaker(bind=dst_engine)

    src_db = SrcSession()
    dst_db = DstSession()
    counts = {
        "chemical_registry_row": 0,
        "management_item": 0,
        "threshold": 0,
        "farmer_insights": 0,
        "feedback_review_queue": 0,
    }

    try:
        # Verify crops/sources/problems exist in target if missing
        src_problems_by_id = {
            p.id: (c.name.strip().lower(), p.name_en.strip().lower())
            for p, c in src_db.query(Problem, Crop).join(Crop, Problem.crop_id == Crop.id).all()
        }
        dst_problem_lookup = _build_problem_lookup(dst_db)
        dst_sources = {s.id for s in dst_db.query(Source.id).all()}

        # 1. ChemicalRegistryRow
        if dst_db.query(ChemicalRegistryRow).count() == 0:
            rows = src_db.query(ChemicalRegistryRow).all()
            batch = []
            for r in rows:
                if r.source_id not in dst_sources:
                    continue
                batch.append(
                    ChemicalRegistryRow(
                        crop=r.crop,
                        target_pest=r.target_pest,
                        active_ingredient=r.active_ingredient,
                        formulation=r.formulation,
                        dose_ai_g_per_ha=r.dose_ai_g_per_ha,
                        dose_formulation_per_ha=r.dose_formulation_per_ha,
                        unit=r.unit,
                        dilution_l_per_ha=r.dilution_l_per_ha,
                        dose_per_liter=r.dose_per_liter,
                        dose_per_liter_unit=r.dose_per_liter_unit,
                        phi_days=r.phi_days,
                        method=r.method,
                        banned_flag=bool(r.banned_flag),
                        restricted_flag=bool(r.restricted_flag),
                        restriction_details=r.restriction_details,
                        source_id=r.source_id,
                        source_asof_date=r.source_asof_date,
                        page=r.page,
                        quote=r.quote,
                        valid_until=r.valid_until,
                        created_at=r.created_at,
                        updated_at=r.updated_at,
                    )
                )
            dst_db.bulk_save_objects(batch)
            dst_db.commit()
            _reset_pg_sequence(dst_db, "chemical_registry_row")
            dst_db.commit()
            counts["chemical_registry_row"] = len(batch)
            logger.info(f"Migrated {len(batch)} rows into chemical_registry_row.")
        else:
            logger.info("chemical_registry_row already populated in target. Skipping.")

        # 2. ManagementItem
        if dst_db.query(ManagementItem).count() == 0:
            items = src_db.query(ManagementItem).all()
            batch = []
            for it in items:
                key = src_problems_by_id.get(it.problem_id)
                dst_pid = dst_problem_lookup.get(key) if key else None
                if not dst_pid or it.source_id not in dst_sources:
                    continue
                batch.append(
                    ManagementItem(
                        problem_id=dst_pid,
                        type=it.type,
                        text=it.text,
                        stage=it.stage,
                        source_id=it.source_id,
                        page=it.page,
                        quote=it.quote,
                        review_status=it.review_status,
                        reviewed_by=it.reviewed_by,
                        reviewed_on=it.reviewed_on,
                        valid_until=it.valid_until,
                        created_at=it.created_at,
                        updated_at=it.updated_at,
                    )
                )
            dst_db.bulk_save_objects(batch)
            dst_db.commit()
            _reset_pg_sequence(dst_db, "management_item")
            dst_db.commit()
            counts["management_item"] = len(batch)
            logger.info(f"Migrated {len(batch)} rows into management_item.")
        else:
            logger.info("management_item already populated in target. Skipping.")

        # 3. Threshold
        if dst_db.query(Threshold).count() == 0:
            thresholds = src_db.query(Threshold).all()
            batch = []
            for th in thresholds:
                key = src_problems_by_id.get(th.problem_id)
                dst_pid = dst_problem_lookup.get(key) if key else None
                if not dst_pid or th.source_id not in dst_sources:
                    continue
                batch.append(
                    Threshold(
                        problem_id=dst_pid,
                        crop=th.crop,
                        pest_name=th.pest_name,
                        etl_value=th.etl_value,
                        unit=th.unit,
                        sampling_method=th.sampling_method,
                        action_trigger=th.action_trigger,
                        source_id=th.source_id,
                        page=th.page,
                        quote=th.quote,
                        created_at=th.created_at,
                    )
                )
            dst_db.bulk_save_objects(batch)
            dst_db.commit()
            _reset_pg_sequence(dst_db, "threshold")
            dst_db.commit()
            counts["threshold"] = len(batch)
            logger.info(f"Migrated {len(batch)} rows into threshold.")
        else:
            logger.info("threshold already populated in target. Skipping.")

        # 4. FarmerInsight
        existing_insights = {r[0] for r in dst_db.query(FarmerInsight.insight_id).all()}
        ins_batch = []
        for fi in src_db.query(FarmerInsight).all():
            if fi.insight_id in existing_insights:
                continue
            ins_batch.append(
                FarmerInsight(
                    insight_id=fi.insight_id,
                    session_id=fi.session_id,
                    created_at=fi.created_at,
                    consent_flag=bool(fi.consent_flag),
                    language=fi.language,
                    district=fi.district,
                    crop=fi.crop,
                    extracted_fields=fi.extracted_fields,
                    transcript=fi.transcript,
                    audio_stored=bool(fi.audio_stored),
                )
            )
        if ins_batch:
            dst_db.bulk_save_objects(ins_batch)
            dst_db.commit()
            _reset_pg_sequence(dst_db, "farmer_insights")
            dst_db.commit()
            counts["farmer_insights"] = len(ins_batch)
            logger.info(f"Migrated {len(ins_batch)} rows into farmer_insights.")

        # 5. ReviewQueueItem
        existing_fb = {r[0] for r in dst_db.query(ReviewQueueItem.feedback_id).all()}
        fb_batch = []
        for rq in src_db.query(ReviewQueueItem).all():
            if rq.feedback_id in existing_fb:
                continue
            fb_batch.append(
                ReviewQueueItem(
                    feedback_id=rq.feedback_id,
                    session_id=rq.session_id,
                    created_at=rq.created_at,
                    district=rq.district,
                    original_crop=rq.original_crop,
                    original_disease=rq.original_disease,
                    corrected_crop=rq.corrected_crop,
                    corrected_disease=rq.corrected_disease,
                    farmer_comment=rq.farmer_comment,
                    consent_flag=bool(rq.consent_flag),
                    status=rq.status,
                    reviewed_by=rq.reviewed_by,
                    review_notes=rq.review_notes,
                    reviewed_at=rq.reviewed_at,
                )
            )
        if fb_batch:
            dst_db.bulk_save_objects(fb_batch)
            dst_db.commit()
            _reset_pg_sequence(dst_db, "feedback_review_queue")
            dst_db.commit()
            counts["feedback_review_queue"] = len(fb_batch)
            logger.info(f"Migrated {len(fb_batch)} rows into feedback_review_queue.")

        print("Migration Summary:", counts)
        return counts
    finally:
        src_db.close()
        dst_db.close()
        src_engine.dispose()
        dst_engine.dispose()


if __name__ == "__main__":
    migrate()
