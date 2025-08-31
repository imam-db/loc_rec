"""
Integration tests for scoring algorithm with database models.

These tests verify that the scoring engine works correctly with actual
GeoHexFeature database models and produces consistent results.
"""

import pytest
from sqlalchemy.orm import Session
from app.services.scoring import ScoringEngine, BusinessCategory, LocationScore
from app.models.geo import GeoHexFeature


class TestScoringEngineIntegration:
    """Integration tests for scoring engine with database models."""
    
    def test_scoring_with_real_geo_hex_feature(self, db_session: Session):
        """Test scoring algorithm with actual GeoHexFeature database model."""
        # Create a real GeoHexFeature instance
        hex_feature = GeoHexFeature(
            h3_id="8a1fb46622dffff",
            city="surabaya",
            pop_density=12000,
            income_proxy=6500000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=2.8
        )
        
        # Add to database session (but don't commit for test isolation)
        db_session.add(hex_feature)
        db_session.flush()  # Make it available in session without committing
        
        # Test scoring with the real model
        result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.COFFEE_SHOP)
        
        assert isinstance(result, LocationScore)
        assert result.h3_id == "8a1fb46622dffff"
        assert 0 <= result.score <= 100
        assert 0.0 <= result.confidence <= 1.0
        assert len(result.factors) == 5
        assert len(result.recommendation) > 0
    
    def test_scoring_consistency_across_categories(self, db_session: Session):
        """Test that scoring is consistent across different business categories."""
        # Create a test location
        hex_feature = GeoHexFeature(
            h3_id="8a1fb46622dfff1",
            city="surabaya",
            pop_density=10000,
            income_proxy=5500000,
            competitor_count=2,
            accessibility_score=6.8,
            risk_score=3.2
        )
        
        db_session.add(hex_feature)
        db_session.flush()
        
        # Test all business categories
        results = {}
        for category in BusinessCategory:
            result = ScoringEngine.calculate_score(hex_feature, category)
            results[category] = result
            
            # Basic validation for each category
            assert isinstance(result, LocationScore)
            assert 0 <= result.score <= 100
            assert len(result.factors) == 5
        
        # Ensure we got results for all categories
        assert len(results) == len(BusinessCategory)
    
    def test_scoring_with_edge_case_data(self, db_session: Session):
        """Test scoring with edge case data values."""
        edge_cases = [
            # (pop_density, income_proxy, competitor_count, accessibility, risk, description)
            (0, 0, 0, 0.0, 0.0, "all_zeros"),
            (1, 1, 1, 0.1, 0.1, "minimal_values"),
            (50000, 50000000, 50, 10.0, 10.0, "extreme_high_values"),
            (None, None, None, None, None, "null_values"),
        ]
        
        for i, (pop, income, comp, access, risk, desc) in enumerate(edge_cases):
            if desc == "null_values":
                # Skip null test as it would require different handling
                continue
                
            hex_feature = GeoHexFeature(
                h3_id=f"8a1fb46622dfff{i}",
                city="surabaya",
                pop_density=pop or 0,
                income_proxy=income or 0,
                competitor_count=comp or 0,
                accessibility_score=access or 0.0,
                risk_score=risk or 0.0
            )
            
            db_session.add(hex_feature)
            db_session.flush()
            
            # Should not raise exceptions even with edge case data
            result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.RESTAURANT)
            
            assert isinstance(result, LocationScore)
            assert 0 <= result.score <= 100
            assert 0.0 <= result.confidence <= 1.0
    
    def test_scoring_performance_with_multiple_locations(self, db_session: Session):
        """Test scoring performance with multiple locations."""
        # Create multiple test locations
        locations = []
        for i in range(10):
            hex_feature = GeoHexFeature(
                h3_id=f"8a1fb46622dff{i:02d}",
                city="surabaya",
                pop_density=5000 + (i * 1000),
                income_proxy=3000000 + (i * 500000),
                competitor_count=i % 6,
                accessibility_score=3.0 + (i * 0.7),
                risk_score=1.0 + (i * 0.8)
            )
            locations.append(hex_feature)
            db_session.add(hex_feature)
        
        db_session.flush()
        
        # Score all locations
        results = []
        for location in locations:
            result = ScoringEngine.calculate_score(location, BusinessCategory.LAUNDRY)
            results.append(result)
        
        # Validate all results
        assert len(results) == 10
        for result in results:
            assert isinstance(result, LocationScore)
            assert 0 <= result.score <= 100
    
    def test_scoring_deterministic_results(self, db_session: Session):
        """Test that scoring produces deterministic results for the same input."""
        hex_feature = GeoHexFeature(
            h3_id="8a1fb46622dffff",
            city="surabaya",
            pop_density=8500,
            income_proxy=4800000,
            competitor_count=4,
            accessibility_score=5.5,
            risk_score=4.2
        )
        
        db_session.add(hex_feature)
        db_session.flush()
        
        # Score the same location multiple times
        results = []
        for _ in range(5):
            result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.BARBERSHOP)
            results.append(result)
        
        # All results should be identical
        first_result = results[0]
        for result in results[1:]:
            assert result.score == first_result.score
            assert result.confidence == first_result.confidence
            assert len(result.factors) == len(first_result.factors)
            assert result.recommendation == first_result.recommendation
    
    def test_factor_calculations_with_database_model(self, db_session: Session):
        """Test individual factor calculations with database model."""
        hex_feature = GeoHexFeature(
            h3_id="8a1fb46622dffff",
            city="surabaya",
            pop_density=15000,  # High density
            income_proxy=8000000,  # High income
            competitor_count=1,  # Low competition
            accessibility_score=9.0,  # Excellent accessibility
            risk_score=1.5  # Low risk
        )
        
        db_session.add(hex_feature)
        db_session.flush()
        
        factors = ScoringEngine.calculate_factors(hex_feature, BusinessCategory.FRIED_CHICKEN)
        
        # Validate factor structure
        assert len(factors) == 5
        
        # Check specific factors for high-quality location
        pop_factor = next(f for f in factors if f.name == "Population Density")
        income_factor = next(f for f in factors if f.name == "Income Level")
        comp_factor = next(f for f in factors if f.name == "Competition Level")
        access_factor = next(f for f in factors if f.name == "Accessibility")
        risk_factor = next(f for f in factors if f.name == "Risk Level")
        
        # High-quality location should have mostly positive factors
        assert pop_factor.score >= 70  # High population density
        assert income_factor.score >= 70  # High income
        assert comp_factor.score >= 80  # Low competition (inverted)
        assert access_factor.score >= 80  # High accessibility
        assert risk_factor.score >= 80  # Low risk (inverted)
    
    def test_confidence_calculation_with_real_data(self, db_session: Session):
        """Test confidence calculation with real database model data."""
        # High quality data should produce high confidence
        high_quality_feature = GeoHexFeature(
            h3_id="8a1fb46622dffff",
            city="surabaya",
            pop_density=12000,
            income_proxy=7000000,
            competitor_count=2,
            accessibility_score=8.0,
            risk_score=2.0
        )
        
        # Poor quality data should produce lower confidence
        poor_quality_feature = GeoHexFeature(
            h3_id="8a1fb46622dfff0",
            city="surabaya",
            pop_density=0,  # Missing data
            income_proxy=0,  # Missing data
            competitor_count=0,
            accessibility_score=0.0,  # Missing data
            risk_score=5.0
        )
        
        db_session.add_all([high_quality_feature, poor_quality_feature])
        db_session.flush()
        
        high_quality_result = ScoringEngine.calculate_score(
            high_quality_feature, BusinessCategory.COFFEE_SHOP
        )
        poor_quality_result = ScoringEngine.calculate_score(
            poor_quality_feature, BusinessCategory.COFFEE_SHOP
        )
        
        # High quality data should have higher confidence
        assert high_quality_result.confidence > poor_quality_result.confidence
        assert high_quality_result.confidence >= 0.7
        assert poor_quality_result.confidence <= 0.6