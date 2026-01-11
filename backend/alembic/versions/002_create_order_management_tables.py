"""create order management tables

Revision ID: 002
Revises: 001
Create Date: 2024-01-09 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy import text


# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create schema if it doesn't exist
    op.execute("CREATE SCHEMA IF NOT EXISTS order_management")
    
    # Create products table
    op.create_table(
        'products',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('price', sa.Float(), nullable=False),
        sa.Column('stock', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        schema='order_management'
    )
    op.create_index(op.f('ix_order_management_products_id'), 'products', ['id'], unique=False, schema='order_management')
    op.create_index(op.f('ix_order_management_products_name'), 'products', ['name'], unique=False, schema='order_management')
    
    # Create enum type for order status (in order_management schema) - only if it doesn't exist
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE order_management.orderstatus AS ENUM ('PENDING', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'CANCELLED');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    # Create orders table - use the existing enum type
    op.create_table(
        'orders',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('status', postgresql.ENUM('PENDING', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'CANCELLED', name='orderstatus', schema='order_management', create_type=False), nullable=False, server_default='PENDING'),
        sa.Column('total_amount', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        schema='order_management'
    )
    op.create_index(op.f('ix_order_management_orders_id'), 'orders', ['id'], unique=False, schema='order_management')
    
    # Create order_items table
    op.create_table(
        'order_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('product_id', sa.Integer(), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('price', sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['order_id'], ['order_management.orders.id'], ),
        sa.ForeignKeyConstraint(['product_id'], ['order_management.products.id'], ),
        schema='order_management'
    )
    op.create_index(op.f('ix_order_management_order_items_id'), 'order_items', ['id'], unique=False, schema='order_management')


def downgrade() -> None:
    op.drop_index(op.f('ix_order_management_order_items_id'), table_name='order_items', schema='order_management')
    op.drop_table('order_items', schema='order_management')
    op.drop_index(op.f('ix_order_management_orders_id'), table_name='orders', schema='order_management')
    op.drop_table('orders', schema='order_management')
    op.drop_index(op.f('ix_order_management_products_name'), table_name='products', schema='order_management')
    op.drop_index(op.f('ix_order_management_products_id'), table_name='products', schema='order_management')
    op.drop_table('products', schema='order_management')
    # Drop enum type
    op.execute("DROP TYPE IF EXISTS order_management.orderstatus")
    # Note: We don't drop the schema in downgrade to avoid data loss
