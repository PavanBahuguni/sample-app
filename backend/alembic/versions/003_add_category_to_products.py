"""Add category to products

Revision ID: 003_add_category
Revises: 002
Create Date: 2024-01-01 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003_add_category'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add category column to products table
    # Note: op.add_column doesn't directly support schema parameter, so we use op.execute
    op.execute("""
        ALTER TABLE order_management.products 
        ADD COLUMN IF NOT EXISTS category VARCHAR
    """)
    # Add index on category for faster filtering
    op.execute("""
        CREATE INDEX IF NOT EXISTS ix_order_management_products_category 
        ON order_management.products (category)
    """)


def downgrade() -> None:
    # Remove index
    op.execute("""
        DROP INDEX IF EXISTS order_management.ix_order_management_products_category
    """)
    # Remove category column
    op.execute("""
        ALTER TABLE order_management.products 
        DROP COLUMN IF EXISTS category
    """)
