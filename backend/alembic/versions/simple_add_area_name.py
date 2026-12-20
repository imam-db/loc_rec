"""Add area_name to geo_hex_features

Revision ID: simple_add_area_name
Revises: c056265ae72e
Create Date: 2025-09-11 11:45:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'simple_add_area_name'
down_revision = 'c056265ae72e'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add area_name column to geo_hex_features
    op.add_column('geo_hex_features', sa.Column('area_name', sa.Text(), nullable=True, comment="Human-readable area name (e.g., 'Ketintang', 'Gubeng')"))
    
    # Add index for better performance
    op.create_index('ix_geo_hex_features_area_name', 'geo_hex_features', ['area_name'])


def downgrade() -> None:
    # Remove index and column
    op.drop_index('ix_geo_hex_features_area_name', table_name='geo_hex_features')
    op.drop_column('geo_hex_features', 'area_name')