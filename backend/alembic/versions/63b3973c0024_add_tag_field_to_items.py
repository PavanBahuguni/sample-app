"""add_tag_field_to_items

Revision ID: 63b3973c0024
Revises: 001
Create Date: 2026-01-09 16:19:20.111837

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '63b3973c0024'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add tag column if it doesn't exist (simple POC approach)
    op.execute("""
        DO $$ 
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name='items' AND column_name='tag'
            ) THEN
                ALTER TABLE items ADD COLUMN tag VARCHAR;
            END IF;
        END $$;
    """)


def downgrade() -> None:
    # Remove tag column if it exists
    op.execute("""
        DO $$ 
        BEGIN
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name='items' AND column_name='tag'
            ) THEN
                ALTER TABLE items DROP COLUMN tag;
            END IF;
        END $$;
    """)
