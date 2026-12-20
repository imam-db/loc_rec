from datetime import datetime
from sqlalchemy import (
    Column, Integer, Text, Float, DateTime, JSON, ForeignKey, 
    CheckConstraint, Index, UniqueConstraint
)
from geoalchemy2 import Geometry
from geoalchemy2.functions import ST_GeomFromText

from app.core.database import Base


class GeoHexFeature(Base):
    """
    H3 hexagonal spatial features with demographic and business data
    Each hex represents approximately 0.7km² at H3 resolution 8
    """
    __tablename__ = "geo_hex_features"

    h3_id = Column(Text, primary_key=True, comment="H3 hexagon ID at resolution 8")
    city = Column(Text, nullable=False, index=True, comment="City name (e.g., 'surabaya')")
    area_name = Column(Text, nullable=True, comment="Human-readable area name (e.g., 'Ketintang', 'Gubeng')")
    geom = Column(
        Geometry('POLYGON', srid=4326), 
        nullable=False,
        comment="Hexagon geometry in WGS84"
    )
    
    # Demographic and economic factors
    pop_density = Column(
        Integer, 
        nullable=False, 
        comment="Population density per km²"
    )
    income_proxy = Column(
        Integer, 
        nullable=False, 
        comment="Average income proxy in IDR"
    )
    
    # Competition and accessibility factors
    competitor_count = Column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Number of competitors in the area"
    )
    accessibility_score = Column(
        Float, 
        nullable=False,
        comment="Accessibility score from 0-10 (transport, roads, etc.)"
    )
    risk_score = Column(
        Float, 
        nullable=False,
        comment="Risk score from 0-10 (crime, natural disasters, etc.)"
    )
    
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Constraints
    __table_args__ = (
        CheckConstraint('pop_density >= 0', name='check_pop_density_positive'),
        CheckConstraint('income_proxy >= 0', name='check_income_proxy_positive'),
        CheckConstraint('competitor_count >= 0', name='check_competitor_count_positive'),
        CheckConstraint(
            'accessibility_score >= 0 AND accessibility_score <= 10', 
            name='check_accessibility_score_range'
        ),
        CheckConstraint(
            'risk_score >= 0 AND risk_score <= 10', 
            name='check_risk_score_range'
        ),
        # Spatial index on geometry column (GIST)
        Index('idx_geo_hex_geom', 'geom', postgresql_using='gist'),
        # Composite index for common queries
        Index('idx_geo_hex_city_pop', 'city', 'pop_density'),
        Index('idx_geo_hex_city_income', 'city', 'income_proxy'),
    )


class HexScore(Base):
    """
    Precomputed scores for each hex and business category combination
    This table enables fast heatmap generation and location scoring
    """
    __tablename__ = "hex_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    h3_id = Column(
        Text, 
        ForeignKey("geo_hex_features.h3_id", ondelete="CASCADE"), 
        nullable=False,
        comment="Reference to H3 hexagon"
    )
    category = Column(
        Text, 
        nullable=False,
        comment="Business category (coffee_shop, restaurant, etc.)"
    )
    score = Column(
        Float, 
        nullable=False,
        comment="Computed score from 0-100"
    )
    factors = Column(
        JSON, 
        nullable=False,
        comment="Detailed scoring factors as JSON"
    )
    confidence = Column(
        Float, 
        nullable=False,
        comment="Confidence level from 0-1"
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Constraints and indexes
    __table_args__ = (
        # Ensure unique combination of hex and category
        UniqueConstraint('h3_id', 'category', name='uq_hex_category'),
        # Score range validation
        CheckConstraint(
            'score >= 0 AND score <= 100', 
            name='check_score_range'
        ),
        # Confidence range validation
        CheckConstraint(
            'confidence >= 0 AND confidence <= 1', 
            name='check_confidence_range'
        ),
        # Performance indexes
        Index('idx_hex_scores_category_score', 'category', 'score', postgresql_using='btree'),
        Index('idx_hex_scores_h3_id', 'h3_id', postgresql_using='hash'),
        Index('idx_hex_scores_created_at', 'created_at'),
    )