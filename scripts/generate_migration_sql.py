import sys
from io import StringIO
sys.path.insert(0, 'backend')

from sqlalchemy.schema import CreateTable, CreateIndex
from app.db.models.treatment_knowledge import (
    Source,
    Problem,
    ManagementItem,
    ChemicalRegistryRow,
    Threshold,
)
from app.db.session import engine

models = [Source, Problem, ManagementItem, ChemicalRegistryRow, Threshold]

print("=== TREATMENT KNOWLEDGE ENGINE: GENERATED DDL ===")
for model in models:
    table = model.__table__
    print(f"\n-- TABLE: {table.name}")
    print(CreateTable(table).compile(engine))
    for index in table.indexes:
        print(CreateIndex(index).compile(engine))

