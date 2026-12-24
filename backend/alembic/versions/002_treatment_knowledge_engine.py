"""treatment knowledge engine schema with sources, problems, management items, cibrc chemical registry, and thresholds

Revision ID: 002_treatment_knowledge_engine
Revises: 001_initial_schema
Create Date: 2026-10-30 15:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002_treatment_knowledge_engine'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Authoritative Source Registry
    op.create_table(
        'source',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('short_name', sa.String(length=150), nullable=True),
        sa.Column('publisher', sa.String(length=255), nullable=False),
        sa.Column('url', sa.Text(), nullable=False),
        sa.Column('asof_date', sa.String(length=50), nullable=True),
        sa.Column('license', sa.String(length=200), nullable=False),
        sa.Column('hash', sa.String(length=64), nullable=False),
        sa.Column('downloaded_on', sa.DateTime(), nullable=True),
        sa.Column('total_pages', sa.Integer(), nullable=True),
        sa.Column('raw_file_location', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_source_id'), 'source', ['id'], unique=False)
    op.create_index(op.f('ix_source_hash'), 'source', ['hash'], unique=False)

    # 2. Comprehensive Problem Entity
    op.create_table(
        'problem',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('crop_id', sa.Integer(), nullable=False),
        sa.Column('name_en', sa.String(length=150), nullable=False),
        sa.Column('name_mr', sa.String(length=150), nullable=True),
        sa.Column('name_hi', sa.String(length=150), nullable=True),
        sa.Column('scientific_name', sa.String(length=150), nullable=True),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('symptoms', sa.Text(), nullable=True),
        sa.Column('differential_ids', sa.Text(), nullable=True),
        sa.Column('favorable_conditions', sa.Text(), nullable=True),
        sa.Column('source_id', sa.String(length=100), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['crop_id'], ['crop.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_id'], ['source.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_problem_id'), 'problem', ['id'], unique=False)
    op.create_index(op.f('ix_problem_crop_id'), 'problem', ['crop_id'], unique=False)
    op.create_index(op.f('ix_problem_name_en'), 'problem', ['name_en'], unique=False)
    op.create_index(op.f('ix_problem_name_mr'), 'problem', ['name_mr'], unique=False)
    op.create_index(op.f('ix_problem_scientific_name'), 'problem', ['scientific_name'], unique=False)
    op.create_index(op.f('ix_problem_category'), 'problem', ['category'], unique=False)
    op.create_index(op.f('ix_problem_source_id'), 'problem', ['source_id'], unique=False)
    op.create_index('ix_problem_crop_category', 'problem', ['crop_id', 'category'], unique=False)

    # 3. Sourced Management Item
    op.create_table(
        'management_item',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('problem_id', sa.Integer(), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('stage', sa.String(length=100), nullable=True),
        sa.Column('source_id', sa.String(length=100), nullable=False),
        sa.Column('page', sa.Integer(), nullable=True),
        sa.Column('quote', sa.String(length=500), nullable=False),
        sa.Column('review_status', sa.String(length=50), nullable=False, server_default='needs_review'),
        sa.Column('reviewed_by', sa.String(length=150), nullable=True),
        sa.Column('reviewed_on', sa.DateTime(), nullable=True),
        sa.Column('valid_until', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['problem_id'], ['problem.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_id'], ['source.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_management_item_id'), 'management_item', ['id'], unique=False)
    op.create_index(op.f('ix_management_item_problem_id'), 'management_item', ['problem_id'], unique=False)
    op.create_index(op.f('ix_management_item_type'), 'management_item', ['type'], unique=False)
    op.create_index(op.f('ix_management_item_source_id'), 'management_item', ['source_id'], unique=False)
    op.create_index(op.f('ix_management_item_review_status'), 'management_item', ['review_status'], unique=False)
    op.create_index(op.f('ix_management_item_valid_until'), 'management_item', ['valid_until'], unique=False)
    op.create_index('ix_management_problem_type', 'management_item', ['problem_id', 'type'], unique=False)
    op.create_index('ix_management_status_expiry', 'management_item', ['review_status', 'valid_until'], unique=False)

    # 4. Statutory CIB&RC Chemical Registry Row
    op.create_table(
        'chemical_registry_row',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('crop', sa.String(length=100), nullable=False),
        sa.Column('target_pest', sa.String(length=200), nullable=False),
        sa.Column('active_ingredient', sa.String(length=200), nullable=False),
        sa.Column('formulation', sa.String(length=100), nullable=False),
        sa.Column('dose_ai_g_per_ha', sa.Float(), nullable=True),
        sa.Column('dose_formulation_per_ha', sa.Float(), nullable=True),
        sa.Column('unit', sa.String(length=50), nullable=False),
        sa.Column('dilution_l_per_ha', sa.Float(), nullable=True),
        sa.Column('dose_per_liter', sa.Float(), nullable=True),
        sa.Column('dose_per_liter_unit', sa.String(length=20), nullable=True),
        sa.Column('phi_days', sa.Integer(), nullable=True),
        sa.Column('method', sa.String(length=100), nullable=True),
        sa.Column('banned_flag', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('restricted_flag', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('restriction_details', sa.Text(), nullable=True),
        sa.Column('source_id', sa.String(length=100), nullable=False),
        sa.Column('source_asof_date', sa.String(length=50), nullable=True),
        sa.Column('page', sa.Integer(), nullable=True),
        sa.Column('quote', sa.String(length=500), nullable=True),
        sa.Column('valid_until', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['source_id'], ['source.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_chemical_registry_row_id'), 'chemical_registry_row', ['id'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_crop'), 'chemical_registry_row', ['crop'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_target_pest'), 'chemical_registry_row', ['target_pest'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_active_ingredient'), 'chemical_registry_row', ['active_ingredient'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_banned_flag'), 'chemical_registry_row', ['banned_flag'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_restricted_flag'), 'chemical_registry_row', ['restricted_flag'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_source_id'), 'chemical_registry_row', ['source_id'], unique=False)
    op.create_index(op.f('ix_chemical_registry_row_valid_until'), 'chemical_registry_row', ['valid_until'], unique=False)
    op.create_index('ix_chem_reg_crop_pest', 'chemical_registry_row', ['crop', 'target_pest'], unique=False)
    op.create_index('ix_chem_reg_active_ingredient', 'chemical_registry_row', ['active_ingredient'], unique=False)
    op.create_index('ix_chem_reg_status_flags', 'chemical_registry_row', ['banned_flag', 'restricted_flag'], unique=False)

    # 5. Economic Threshold Level (ETL)
    op.create_table(
        'threshold',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('problem_id', sa.Integer(), nullable=False),
        sa.Column('crop', sa.String(length=100), nullable=False),
        sa.Column('pest_name', sa.String(length=150), nullable=False),
        sa.Column('etl_value', sa.Float(), nullable=False),
        sa.Column('unit', sa.String(length=100), nullable=False),
        sa.Column('sampling_method', sa.Text(), nullable=True),
        sa.Column('action_trigger', sa.Text(), nullable=False),
        sa.Column('source_id', sa.String(length=100), nullable=False),
        sa.Column('page', sa.Integer(), nullable=True),
        sa.Column('quote', sa.String(length=500), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['problem_id'], ['problem.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_id'], ['source.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_threshold_id'), 'threshold', ['id'], unique=False)
    op.create_index(op.f('ix_threshold_problem_id'), 'threshold', ['problem_id'], unique=False)
    op.create_index(op.f('ix_threshold_crop'), 'threshold', ['crop'], unique=False)
    op.create_index(op.f('ix_threshold_source_id'), 'threshold', ['source_id'], unique=False)
    op.create_index('ix_threshold_crop_pest', 'threshold', ['crop', 'pest_name'], unique=False)


def downgrade() -> None:
    op.drop_table('threshold')
    op.drop_table('chemical_registry_row')
    op.drop_table('management_item')
    op.drop_table('problem')
    op.drop_table('source')

