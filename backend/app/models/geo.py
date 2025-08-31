from datetime import datetime
from sqlalchemy import Column, Integer, Text, Float, DateTime, JSON, ForeignKey
from geoalchemy2 import Geometry

from app.core.database import Base


class GeoHexFeature(Base):
    """
    H3 hexagonal spatial features with demographic and business data
    """
    __tablename__ = "geo_hex_features"

    h3_id = Column(Text, primary_key=True)
    city = Column(Text, nullable=False)
    geom = Column(Geometry('POLYGON', srid=4326))
    pop_density = Column(Integer)  # Population per km²
    income_proxy = Column(Integer)  # Income proxy in IDR
    competitor_count = Column(Integer)  # Number of competitors in category
    accessibility_score = Column(Float)  # 0-10 accessibility score
    risk_score = Column(Float)  # 0-10 risk score
    updated_at = Column(DateTime, default=datetime.utcnow)


class HexScore(Base):
    """
    Precomputed scores for each hex and business category combination
    """
    __tablename__ = "hex_scores"

    id = Column(Integer, primary_key=True)
    h3_id = Column(Text, ForeignKey("geo_hex_features.h3_id"), nullable=False)
    category = Column(Text, nullable=False)
    score = Column(Float, nullable=False)
    factors = Column(JSON)  # Store factor details as JSON
    confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)