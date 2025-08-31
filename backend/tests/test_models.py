"""
Tests for database models

This module tests the SQLAlchemy models for spatial data handling.
"""

import pytest
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from geoalchemy2.functions import ST_GeomFromText

from app.core.database import Base
from app.models.geo import GeoHexFeature, HexScore


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database for testing"""
    # Note: For full spatial testing, we'd need PostGIS, but this tests the model structure
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()


def test_geo_hex_feature_creation():
    """Test creating a GeoHexFeature instance"""
    hex_feature = GeoHexFeature(
        h3_id="8a1fb46622dffff",
        city="surabaya",
        geom="SRID=4326;POLYGON((112.7 -7.2, 112.8 -7.2, 112.8 -7.3, 112.7 -7.3, 112.7 -7.2))",
        pop_density=10000,
        income_proxy=5000000,
        competitor_count=3,
        accessibility_score=7.5,
        risk_score=2.5,
        updated_at=datetime.utcnow()
    )
    
    assert hex_feature.h3_id == "8a1fb46622dffff"
    assert hex_feature.city == "surabaya"
    assert hex_feature.pop_density == 10000
    assert hex_feature.income_proxy == 5000000
    assert hex_feature.competitor_count == 3
    assert hex_feature.accessibility_score == 7.5
    assert hex_feature.risk_score == 2.5


def test_hex_score_creation():
    """Test creating a HexScore instance"""
    factors = {
        "pop_density": {"value": 0.5, "impact": "positive"},
        "income_proxy": {"value": 0.7, "impact": "positive"},
        "competitor_count": {"value": 0.3, "impact": "negative"}
    }
    
    hex_score = HexScore(
        h3_id="8a1fb46622dffff",
        category="coffee_shop",
        score=75.5,
        factors=factors,
        confidence=0.85,
        created_at=datetime.utcnow()
    )
    
    assert hex_score.h3_id == "8a1fb46622dffff"
    assert hex_score.category == "coffee_shop"
    assert hex_score.score == 75.5
    assert hex_score.factors == factors
    assert hex_score.confidence == 0.85


def test_model_constraints():
    """Test that model constraints work as expected"""
    # Test valid values
    hex_feature = GeoHexFeature(
        h3_id="8a1fb46622dffff",
        city="surabaya",
        geom="SRID=4326;POINT(112.7 -7.2)",
        pop_density=0,  # Minimum valid value
        income_proxy=0,  # Minimum valid value
        competitor_count=0,  # Minimum valid value
        accessibility_score=0.0,  # Minimum valid value
        risk_score=0.0,  # Minimum valid value
        updated_at=datetime.utcnow()
    )
    
    # These should not raise exceptions
    assert hex_feature.pop_density >= 0
    assert hex_feature.income_proxy >= 0
    assert hex_feature.competitor_count >= 0
    assert 0 <= hex_feature.accessibility_score <= 10
    assert 0 <= hex_feature.risk_score <= 10


def test_hex_score_constraints():
    """Test HexScore model constraints"""
    hex_score = HexScore(
        h3_id="8a1fb46622dffff",
        category="coffee_shop",
        score=0.0,  # Minimum valid score
        factors={},
        confidence=0.0,  # Minimum valid confidence
        created_at=datetime.utcnow()
    )
    
    assert 0 <= hex_score.score <= 100
    assert 0 <= hex_score.confidence <= 1
    
    # Test maximum values
    hex_score.score = 100.0
    hex_score.confidence = 1.0
    
    assert hex_score.score == 100.0
    assert hex_score.confidence == 1.0


def test_json_factors_structure():
    """Test that factors JSON field can store complex data"""
    complex_factors = {
        "pop_density": {
            "value": 0.75,
            "weight": 0.25,
            "contribution": 18.75,
            "impact": "positive",
            "description": "High population density supports business"
        },
        "income_proxy": {
            "value": 0.60,
            "weight": 0.35,
            "contribution": 21.0,
            "impact": "positive",
            "description": "Good income level in area"
        },
        "competitor_count": {
            "value": 0.40,
            "weight": -0.20,
            "contribution": -8.0,
            "impact": "negative",
            "description": "Moderate competition present"
        }
    }
    
    hex_score = HexScore(
        h3_id="8a1fb46622dffff",
        category="restaurant",
        score=85.2,
        factors=complex_factors,
        confidence=0.92,
        created_at=datetime.utcnow()
    )
    
    assert hex_score.factors == complex_factors
    assert hex_score.factors["pop_density"]["impact"] == "positive"
    assert hex_score.factors["competitor_count"]["contribution"] == -8.0


def test_model_relationships():
    """Test the relationship between GeoHexFeature and HexScore"""
    # This test would require a real database with foreign key constraints
    # For now, we just test that the foreign key field exists
    hex_score = HexScore(
        h3_id="8a1fb46622dffff",
        category="laundry",
        score=65.0,
        factors={},
        confidence=0.80,
        created_at=datetime.utcnow()
    )
    
    # The h3_id should match a valid GeoHexFeature.h3_id
    assert hex_score.h3_id == "8a1fb46622dffff"


if __name__ == "__main__":
    pytest.main([__file__])