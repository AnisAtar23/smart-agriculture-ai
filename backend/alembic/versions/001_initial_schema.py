"""initial schema with knowledge base, marketplace, and expert consultation

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-09-28 12:25:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Existing Knowledge Base Tables (Crop, Disease, ManagementOption, EvidenceMetadata)
    op.create_table(
        'crop',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('scientific_name', sa.String(length=150), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_crop_id'), 'crop', ['id'], unique=False)
    op.create_index(op.f('ix_crop_name'), 'crop', ['name'], unique=True)

    op.create_table(
        'disease',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('crop_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=150), nullable=False),
        sa.Column('pathogen', sa.String(length=150), nullable=True),
        sa.Column('symptoms', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['crop_id'], ['crop.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_disease_crop_id'), 'disease', ['crop_id'], unique=False)
    op.create_index(op.f('ix_disease_id'), 'disease', ['id'], unique=False)
    op.create_index(op.f('ix_disease_name'), 'disease', ['name'], unique=False)

    op.create_table(
        'management_option',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('disease_id', sa.Integer(), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('active_ingredient_or_method', sa.Text(), nullable=False),
        sa.Column('dosage_and_application', sa.Text(), nullable=True),
        sa.Column('timing_guidelines', sa.Text(), nullable=True),
        sa.Column('safety_interval_days', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['disease_id'], ['disease.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_management_option_disease_id'), 'management_option', ['disease_id'], unique=False)
    op.create_index(op.f('ix_management_option_id'), 'management_option', ['id'], unique=False)

    op.create_table(
        'evidence_metadata',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('management_option_id', sa.Integer(), nullable=False),
        sa.Column('source_type', sa.String(length=150), nullable=False),
        sa.Column('citation', sa.Text(), nullable=False),
        sa.Column('trial_count', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('efficacy_rate_pct', sa.Float(), nullable=False),
        sa.Column('confidence_grade', sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(['management_option_id'], ['management_option.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('management_option_id')
    )
    op.create_index(op.f('ix_evidence_metadata_id'), 'evidence_metadata', ['id'], unique=False)

    # 2. Users (JWT Authentication & RBAC)
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('role', sa.String(length=50), nullable=False, server_default='FARMER'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    # 3. Verified Seller
    op.create_table(
        'seller',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('business_name', sa.String(length=255), nullable=False),
        sa.Column('license_number', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('rating', sa.Float(), nullable=False, server_default='4.5'),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('address', sa.Text(), nullable=False),
        sa.Column('city', sa.String(length=100), nullable=False),
        sa.Column('state', sa.String(length=100), nullable=False),
        sa.Column('pincode', sa.String(length=10), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('license_number')
    )
    op.create_index(op.f('ix_seller_city'), 'seller', ['city'], unique=False)
    op.create_index(op.f('ix_seller_id'), 'seller', ['id'], unique=False)
    op.create_index(op.f('ix_seller_latitude'), 'seller', ['latitude'], unique=False)
    op.create_index(op.f('ix_seller_license_number'), 'seller', ['license_number'], unique=True)
    op.create_index(op.f('ix_seller_longitude'), 'seller', ['longitude'], unique=False)
    op.create_index(op.f('ix_seller_pincode'), 'seller', ['pincode'], unique=False)

    # 4. Product Catalog (Linked to management_option_id)
    op.create_table(
        'product',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('management_option_id', sa.Integer(), nullable=False),
        sa.Column('commercial_name', sa.String(length=255), nullable=False),
        sa.Column('brand_name', sa.String(length=255), nullable=False),
        sa.Column('formulation', sa.String(length=100), nullable=True),
        sa.Column('active_ingredient', sa.String(length=255), nullable=False),
        sa.Column('package_size', sa.String(length=50), nullable=False),
        sa.Column('manufacturer', sa.String(length=255), nullable=False),
        sa.Column('cibrc_registration', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['management_option_id'], ['management_option.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_product_commercial_name'), 'product', ['commercial_name'], unique=False)
    op.create_index(op.f('ix_product_id'), 'product', ['id'], unique=False)
    op.create_index(op.f('ix_product_management_option_id'), 'product', ['management_option_id'], unique=False)

    # 5. Price Listings
    op.create_table(
        'price_listing',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('seller_id', sa.Integer(), nullable=False),
        sa.Column('mrp', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('selling_price', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('stock_quantity', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_available', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('delivery_available', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('delivery_fee', sa.Numeric(precision=10, scale=2), nullable=False, server_default='0.00'),
        sa.Column('estimated_delivery_days', sa.Integer(), nullable=False, server_default='2'),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['product_id'], ['product.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['seller_id'], ['seller.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_price_listing_id'), 'price_listing', ['id'], unique=False)
    op.create_index(op.f('ix_price_listing_product_id'), 'price_listing', ['product_id'], unique=False)
    op.create_index(op.f('ix_price_listing_seller_id'), 'price_listing', ['seller_id'], unique=False)

    # 6. Cart Item
    op.create_table(
        'cart_item',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.String(length=128), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('listing_id', sa.Integer(), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['listing_id'], ['price_listing.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_cart_item_id'), 'cart_item', ['id'], unique=False)
    op.create_index(op.f('ix_cart_item_listing_id'), 'cart_item', ['listing_id'], unique=False)
    op.create_index(op.f('ix_cart_item_session_id'), 'cart_item', ['session_id'], unique=False)
    op.create_index(op.f('ix_cart_item_user_id'), 'cart_item', ['user_id'], unique=False)

    # 7. Orders & Order Items
    op.create_table(
        'orders',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_number', sa.String(length=50), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('farmer_name', sa.String(length=255), nullable=False),
        sa.Column('farmer_phone', sa.String(length=20), nullable=False),
        sa.Column('delivery_address', sa.Text(), nullable=False),
        sa.Column('city', sa.String(length=100), nullable=False),
        sa.Column('pincode', sa.String(length=10), nullable=False),
        sa.Column('total_amount', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('payment_method', sa.String(length=50), nullable=False, server_default='Cash on Delivery / Store Pickup'),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='PENDING'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_orders_id'), 'orders', ['id'], unique=False)
    op.create_index(op.f('ix_orders_order_number'), 'orders', ['order_number'], unique=True)
    op.create_index(op.f('ix_orders_user_id'), 'orders', ['user_id'], unique=False)

    op.create_table(
        'order_item',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('listing_id', sa.Integer(), nullable=True),
        sa.Column('product_name', sa.String(length=255), nullable=False),
        sa.Column('seller_name', sa.String(length=255), nullable=False),
        sa.Column('unit_price', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('subtotal', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.ForeignKeyConstraint(['listing_id'], ['price_listing.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_order_item_id'), 'order_item', ['id'], unique=False)
    op.create_index(op.f('ix_order_item_order_id'), 'order_item', ['order_id'], unique=False)

    # 8. Expert Consultation & Chat
    op.create_table(
        'consultation_request',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('ticket_id', sa.String(length=50), nullable=False),
        sa.Column('farmer_id', sa.Integer(), nullable=True),
        sa.Column('farmer_name', sa.String(length=255), nullable=False),
        sa.Column('farmer_phone', sa.String(length=20), nullable=False),
        sa.Column('crop_name', sa.String(length=100), nullable=False),
        sa.Column('suspected_disease', sa.String(length=255), nullable=True),
        sa.Column('diagnosis_confidence', sa.Float(), nullable=True),
        sa.Column('trigger_reason', sa.String(length=255), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('assigned_expert_id', sa.Integer(), nullable=True),
        sa.Column('assigned_expert_name', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='OPEN'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['assigned_expert_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['farmer_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_consultation_request_assigned_expert_id'), 'consultation_request', ['assigned_expert_id'], unique=False)
    op.create_index(op.f('ix_consultation_request_farmer_id'), 'consultation_request', ['farmer_id'], unique=False)
    op.create_index(op.f('ix_consultation_request_id'), 'consultation_request', ['id'], unique=False)
    op.create_index(op.f('ix_consultation_request_ticket_id'), 'consultation_request', ['ticket_id'], unique=True)

    op.create_table(
        'consultation_message',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('consultation_id', sa.Integer(), nullable=False),
        sa.Column('sender_id', sa.Integer(), nullable=True),
        sa.Column('sender_type', sa.String(length=50), nullable=False),
        sa.Column('sender_name', sa.String(length=100), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['consultation_id'], ['consultation_request.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['sender_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_consultation_message_consultation_id'), 'consultation_message', ['consultation_id'], unique=False)
    op.create_index(op.f('ix_consultation_message_id'), 'consultation_message', ['id'], unique=False)


def downgrade() -> None:
    op.drop_table('consultation_message')
    op.drop_table('consultation_request')
    op.drop_table('order_item')
    op.drop_table('orders')
    op.drop_table('cart_item')
    op.drop_table('price_listing')
    op.drop_table('product')
    op.drop_table('seller')
    op.drop_table('users')
    op.drop_table('evidence_metadata')
    op.drop_table('management_option')
    op.drop_table('disease')
    op.drop_table('crop')
