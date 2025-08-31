"""Initial migration with PostGIS and spatial tables

This migration creates the foundational spatial database schema for the Location Intelligence MVP.
It includes:
- PostGIS extension for spatial operations
- H3 hexagonal spatial indexing tables
- Precomputed scoring tables for performance
- Spatial indexes using GIST for optimal query performance

Revision ID: 240f5623b316
Revises: 
Create Date: 2025-08-31 12:29:32.725923

"""
from alembic import op
import sqlalchemy as sa
import geoalchemy2
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = '240f5623b316'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable PostGIS extension
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    
    # Create geo_hex_features table with H3 spatial indexing
    op.create_table(
        'geo_hex_features',
        sa.Column('h3_id', sa.Text(), nullable=False, comment='H3 hexagon ID at resolution 8'),
        sa.Column('city', sa.Text(), nullable=False, comment="City name (e.g., 'surabaya')"),
        sa.Column('geom', geoalchemy2.types.Geometry(
            geometry_type='POLYGON', 
            srid=4326, 
            spatial_index=False  # We'll create custom GIST index
        ), nullable=False, comment='Hexagon geometry in WGS84'),
        sa.Column('pop_density', sa.Integer(), nullable=False, comment='Population density per km²'),
        sa.Column('income_proxy', sa.Integer(), nullable=False, comment='Average income proxy in IDR'),
        sa.Column('competitor_count', sa.Integer(), nullable=False, comment='Number of competitors in the area'),
        sa.Column('accessibility_score', sa.Float(), nullable=False, comment='Accessibility score from 0-10 (transport, roads, etc.)'),
        sa.Column('risk_score', sa.Float(), nullable=False, comment='Risk score from 0-10 (crime, natural disasters, etc.)'),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint('pop_density >= 0', name='check_pop_density_positive'),
        sa.CheckConstraint('income_proxy >= 0', name='check_income_proxy_positive'),
        sa.CheckConstraint('competitor_count >= 0', name='check_competitor_count_positive'),
        sa.CheckConstraint('accessibility_score >= 0 AND accessibility_score <= 10', name='check_accessibility_score_range'),
        sa.CheckConstraint('risk_score >= 0 AND risk_score <= 10', name='check_risk_score_range'),
        sa.PrimaryKeyConstraint('h3_id')
    )
    
    # Create hex_scores table for precomputed scores
    op.create_table(
        'hex_scores',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('h3_id', sa.Text(), nullable=False, comment='Reference to H3 hexagon'),
        sa.Column('category', sa.Text(), nullable=False, comment='Business category (coffee_shop, restaurant, etc.)'),
        sa.Column('score', sa.Float(), nullable=False, comment='Computed score from 0-100'),
        sa.Column('factors', postgresql.JSON(astext_type=sa.Text()), nullable=False, comment='Detailed scoring factors as JSON'),
        sa.Column('confidence', sa.Float(), nullable=False, comment='Confidence level from 0-1'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint('score >= 0 AND score <= 100', name='check_score_range'),
        sa.CheckConstraint('confidence >= 0 AND confidence <= 1', name='check_confidence_range'),
        sa.ForeignKeyConstraint(['h3_id'], ['geo_hex_features.h3_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('h3_id', 'category', name='uq_hex_category')
    )
    
    # Create indexes for optimal performance
    
    # Spatial index on geometry column using GIST
    op.execute("CREATE INDEX idx_geo_hex_geom ON geo_hex_features USING GIST (geom)")
    
    # Regular indexes on geo_hex_features
    op.create_index('idx_geo_hex_city', 'geo_hex_features', ['city'])
    op.create_index('idx_geo_hex_city_pop', 'geo_hex_features', ['city', 'pop_density'])
    op.create_index('idx_geo_hex_city_income', 'geo_hex_features', ['city', 'income_proxy'])
    
    # Performance indexes on hex_scores
    op.create_index('idx_hex_scores_category_score', 'hex_scores', ['category', 'score'])
    op.create_index('idx_hex_scores_h3_id', 'hex_scores', ['h3_id'], postgresql_using='hash')
    op.create_index('idx_hex_scores_created_at', 'hex_scores', ['created_at'])


def downgrade() -> None:
    # Drop indexes first
    op.drop_index('idx_hex_scores_created_at', table_name='hex_scores')
    op.drop_index('idx_hex_scores_h3_id', table_name='hex_scores')
    op.drop_index('idx_hex_scores_category_score', table_name='hex_scores')
    op.drop_index('idx_geo_hex_city_income', table_name='geo_hex_features')
    op.drop_index('idx_geo_hex_city_pop', table_name='geo_hex_features')
    op.drop_index('idx_geo_hex_city', table_name='geo_hex_features')
    op.execute("DROP INDEX IF EXISTS idx_geo_hex_geom")
    
    # Drop tables
    op.drop_table('hex_scores')
    op.drop_table('geo_hex_features')
    
    # Note: We don't drop PostGIS extension as it might be used by other applications