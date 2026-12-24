"""
Safe Migration Runner for Treatment Knowledge Engine (Phase T2)
Applies table creation and indexing without altering or losing existing tables.
"""
import sys
sys.path.insert(0, 'backend')

from sqlalchemy import inspect
from app.db.base import Base
from app.db.session import engine
from app.db.models.treatment_knowledge import (
    Source,
    Problem,
    ManagementItem,
    ChemicalRegistryRow,
    Threshold,
)

def run_migration():
    print("Connecting to database...")
    insp = inspect(engine)
    existing_tables = set(insp.get_table_names())
    print(f"Existing tables prior to migration ({len(existing_tables)}):", sorted(list(existing_tables)))

    new_tables = ["source", "problem", "management_item", "chemical_registry_row", "threshold"]
    to_create = [t for t in new_tables if t not in existing_tables]

    if not to_create:
        print("All Treatment Knowledge Engine tables already exist!")
        return

    print(f"Tables to be created ({len(to_create)}): {to_create}")
    # Safely creates only tables that do not exist yet
    Base.metadata.create_all(bind=engine)

    insp_after = inspect(engine)
    tables_after = set(insp_after.get_table_names())
    print(f"Tables after migration ({len(tables_after)}):", sorted(list(tables_after)))

    # Verify existing tables remained intact
    preserved = existing_tables.issubset(tables_after)
    print(f"All existing tables preserved: {preserved}")

    # Verify all new tables are present
    created_ok = all(t in tables_after for t in new_tables)
    print(f"All new Treatment Knowledge Engine tables created: {created_ok}")

if __name__ == "__main__":
    run_migration()

