from datetime import datetime
from sqlalchemy import (
    Column, Integer, Text, Float, DateTime, JSON, ForeignKey, 
    CheckConstraint, Index, UniqueConstraint
)
# Temporary: Comment out GeoAlchemy2 imports to avoid PostGIS dependency
# from geoalchemy2 import Geometry
# from geoalchemy2.functions import ST_GeomFromText

from app.core.database import Base


class GeoHexFeature(Base):
    """
    H3 hexagonal spatial features with demographic and business data
    Each hex represents approximately 0.7km² at H3 resolution 8
    """
    __tablename__ = "geo_hex_features"

    h3_id = Column(Text, primary_key=True, comment="H3 hexagon ID at resolution 8")
    city = Column(Text, nullable=False, index=True, comment="City name (e.g., 'surabaya')")
    # Temporary: Comment out geometry column to avoid PostGIS dependency
    # geom = Column(
    #     Geometry('POLYGON', srid=4326), 
    #     nullable=False,
    #     comment="Hexagon geometry in WGS84"
    # )
    
    # Demographic and economic factors
    pop_density = Column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Population density per km²"
    )
    
    avg_income = Column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Average household income (IDR thousands)"
    )
    
    foot_traffic = Column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Daily foot traffic estimate"
    )
    
    # Competition factors
    competitor_density = Column(
        Float, 
        nullable=False, 
        default=0.0,
        comment="Number of competitors per km²"
    )
    
    market_saturation = Column(
        Float, 
        nullable=False, 
        default=0.0,
        comment="Market saturation score (0-1)"
    )
    
    # Infrastructure and accessibility
    transport_access = Column(
        Float, 
        nullable=False, 
        default=0.0,
        comment="Public transport accessibility score (0-1)"
    )
    
    road_density = Column(
        Float, 
        nullable=False, 
        default=0.0,
        comment="Road network density (km/km²)"
    )
    
    # Business environment
    commercial_activity = Column(
        Float, 
        nullable=False, 
        default=0.0,
        comment="Commercial activity index (0-1)"
    )
    
    rent_cost = Column(
        Integer, 
        nullable=False, 
        default=0,
        comment="Average rent cost (IDR thousands per m²)"
    )
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional business intelligence data
    metadata = Column(JSON, comment="Additional metadata and analytics")
    
    # Constraints
    __table_args__ = (
        CheckConstraint('pop_density >= 0', name='check_pop_density_positive'),
        CheckConstraint('avg_income >= 0', name='check_avg_income_positive'),
        CheckConstraint('foot_traffic >= 0', name='check_foot_traffic_positive'),
        CheckConstraint('competitor_density >= 0', name='check_competitor_density_positive'),
        CheckConstraint('market_saturation >= 0 AND market_saturation <= 1', name='check_market_saturation_range'),
        CheckConstraint('transport_access >= 0 AND transport_access <= 1', name='check_transport_access_range'),
        CheckConstraint('road_density >= 0', name='check_road_density_positive'),
        CheckConstraint('commercial_activity >= 0 AND commercial_activity <= 1', name='check_commercial_activity_range'),
        CheckConstraint('rent_cost >= 0', name='check_rent_cost_positive'),
        Index('idx_geo_hex_city', 'city'),
        Index('idx_geo_hex_pop_density', 'pop_density'),
        Index('idx_geo_hex_foot_traffic', 'foot_traffic'),
    )


class HexScore(Base):
    """
    Business location scores for each hexagon and category combination
    """
    __tablename__ = "hex_scores"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    h3_id = Column(
        Text, 
        ForeignKey('geo_hex_features.h3_id', ondelete='CASCADE'),
        nullable=False,
        index=True,
        comment="Reference to H3 hexagon"
    )
    
    category = Column(
        Text, 
        nullable=False, 
        index=True,
        comment="Business category (e.g., 'restaurant', 'coffee_shop')"
    )
    
    score = Column(
        Float, 
        nullable=False,
        comment="Location suitability score (0-100)"
    )
    
    # Score components for transparency
    demographic_score = Column(Float, nullable=False, default=0.0)
    competition_score = Column(Float, nullable=False, default=0.0)
    accessibility_score = Column(Float, nullable=False, default=0.0)
    market_score = Column(Float, nullable=False, default=0.0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional scoring metadata
    scoring_metadata = Column(JSON, comment="Detailed scoring breakdown and parameters")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('h3_id', 'category', name='uq_hex_category'),
        CheckConstraint('score >= 0 AND score <= 100', name='check_score_range'),
        CheckConstraint('demographic_score >= 0 AND demographic_score <= 100', name='check_demographic_score_range'),
        CheckConstraint('competition_score >= 0 AND competition_score <= 100', name='check_competition_score_range'),
        CheckConstraint('accessibility_score >= 0 AND accessibility_score <= 100', name='check_accessibility_score_range'),
        CheckConstraint('market_score >= 0 AND market_score <= 100', name='check_market_score_range'),
        Index('idx_hex_score_category', 'category'),
        Index('idx_hex_score_score', 'score'),
        Index('idx_hex_score_h3_category', 'h3_id', 'category'),
    )