"""
Tests for scoring algorithm with actual database models.

These tests verify that the scoring engine works correctly with real
GeoHexFeature instances (without requiring database connection).
"""

import pytest
from app.services.scoring import ScoringEngine, BusinessCategory, LocationScore
from app.models.geo import GeoHexFeature


class TestScoringWithModels:
    """Test scoring engine with actual GeoHexFeature model instances."""
    
    def test_scoring_with_real_model_instance(self):
        """Test scoring with an actual GeoHexFeature model instance."""
        # Create a real GeoHexFeature instance (not mocked)
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "8a1fb46622dffff"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 12000
        hex_feature.income_proxy = 6500000
        hex_feature.competitor_count = 3
        hex_feature.accessibility_score = 7.5
        hex_feature.risk_score = 2.8
        
        # Test scoring with the real model
        result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.COFFEE_SHOP)
        
        assert isinstance(result, LocationScore)
        assert result.h3_id == "8a1fb46622dffff"
        assert 0 <= result.score <= 100
        assert 0.0 <= result.confidence <= 1.0
        assert len(result.factors) == 5
        assert len(result.recommendation) > 0
    
    def test_scoring_all_categories_with_model(self):
        """Test scoring all business categories with a real model instance."""
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "8a1fb46622dfff1"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 10000
        hex_feature.income_proxy = 5500000
        hex_feature.competitor_count = 2
        hex_feature.accessibility_score = 6.8
        hex_feature.risk_score = 3.2
        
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
    
    def test_model_attribute_access(self):
        """Test that the scoring engine correctly accesses model attributes."""
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "test_attributes"
        hex_feature.pop_density = 8500
        hex_feature.income_proxy = 4800000
        hex_feature.competitor_count = 4
        hex_feature.accessibility_score = 5.5
        hex_feature.risk_score = 4.2
        
        factors = ScoringEngine.calculate_factors(hex_feature, BusinessCategory.LAUNDRY)
        
        # Verify that factors reflect the actual model values
        pop_factor = next(f for f in factors if f.name == "Population Density")
        assert "8,500" in pop_factor.value or "8500" in pop_factor.value
        
        income_factor = next(f for f in factors if f.name == "Income Level")
        assert "4,800,000" in income_factor.value or "4800000" in income_factor.value
        
        comp_factor = next(f for f in factors if f.name == "Competition Level")
        assert "4" in comp_factor.value
    
    def test_model_with_edge_case_values(self):
        """Test model with edge case values."""
        edge_cases = [
            # (pop_density, income_proxy, competitor_count, accessibility, risk, description)
            (1, 1, 0, 0.1, 0.1, "minimal_values"),
            (50000, 50000000, 50, 10.0, 10.0, "extreme_high_values"),
        ]
        
        for i, (pop, income, comp, access, risk, desc) in enumerate(edge_cases):
            hex_feature = GeoHexFeature()
            hex_feature.h3_id = f"test_edge_{i}"
            hex_feature.city = "surabaya"
            hex_feature.pop_density = pop
            hex_feature.income_proxy = income
            hex_feature.competitor_count = comp
            hex_feature.accessibility_score = access
            hex_feature.risk_score = risk
            
            # Should not raise exceptions even with edge case data
            result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.RESTAURANT)
            
            assert isinstance(result, LocationScore)
            assert 0 <= result.score <= 100
            assert 0.0 <= result.confidence <= 1.0
    
    def test_model_deterministic_scoring(self):
        """Test that scoring with the same model produces deterministic results."""
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "test_deterministic"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 9500
        hex_feature.income_proxy = 5200000
        hex_feature.competitor_count = 3
        hex_feature.accessibility_score = 6.8
        hex_feature.risk_score = 3.5
        
        # Score the same model multiple times
        results = []
        for _ in range(5):
            result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.BARBERSHOP)
            results.append(result)
        
        # All results should be identical
        first_result = results[0]
        for result in results[1:]:
            assert result.score == first_result.score
            assert result.confidence == first_result.confidence
            assert result.recommendation == first_result.recommendation
            assert len(result.factors) == len(first_result.factors)
    
    def test_model_high_quality_location(self):
        """Test scoring with a high-quality location model."""
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "test_high_quality"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 18000  # Very high density
        hex_feature.income_proxy = 9000000  # High income
        hex_feature.competitor_count = 1  # Low competition
        hex_feature.accessibility_score = 9.2  # Excellent accessibility
        hex_feature.risk_score = 1.2  # Low risk
        
        result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.COFFEE_SHOP)
        
        # Should produce high score and confidence
        assert result.score >= 70
        assert result.confidence >= 0.7
        assert "prospektif" in result.recommendation.lower()
        
        # Most factors should be positive
        positive_factors = [f for f in result.factors if f.impact == "positive"]
        assert len(positive_factors) >= 3
    
    def test_model_low_quality_location(self):
        """Test scoring with a low-quality location model."""
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "test_low_quality"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 800  # Very low density
        hex_feature.income_proxy = 2200000  # Low income
        hex_feature.competitor_count = 12  # High competition
        hex_feature.accessibility_score = 2.1  # Poor accessibility
        hex_feature.risk_score = 8.5  # High risk
        
        result = ScoringEngine.calculate_score(hex_feature, BusinessCategory.RESTAURANT)
        
        # Should produce low score
        assert result.score <= 50
        assert "kurang prospektif" in result.recommendation.lower() or "potensi sedang" in result.recommendation.lower()
        
        # Most factors should be negative
        negative_factors = [f for f in result.factors if f.impact == "negative"]
        assert len(negative_factors) >= 2
    
    def test_model_factor_calculations(self):
        """Test individual factor calculations with model."""
        hex_feature = GeoHexFeature()
        hex_feature.h3_id = "test_factors"
        hex_feature.city = "surabaya"
        hex_feature.pop_density = 15000  # High density
        hex_feature.income_proxy = 8000000  # High income
        hex_feature.competitor_count = 1  # Low competition
        hex_feature.accessibility_score = 9.0  # Excellent accessibility
        hex_feature.risk_score = 1.5  # Low risk
        
        factors = ScoringEngine.calculate_factors(hex_feature, BusinessCategory.FRIED_CHICKEN)
        
        # Validate factor structure
        assert len(factors) == 5
        
        # Check specific factors for high-quality location
        pop_factor = next(f for f in factors if f.name == "Population Density")
        income_factor = next(f for f in factors if f.name == "Income Level")
        comp_factor = next(f for f in factors if f.name == "Competition Level")
        access_factor = next(f for f in factors if f.name == "Accessibility")
        risk_factor = next(f for f in factors if f.name == "Risk Level")
        
        # High-quality location should have mostly high scores
        assert pop_factor.score >= 70  # High population density
        assert income_factor.score >= 50  # Good income (8M out of 12M max)
        assert comp_factor.score >= 80  # Low competition (inverted)
        assert access_factor.score >= 80  # High accessibility
        assert risk_factor.score >= 80  # Low risk (inverted)
    
    def test_model_confidence_calculation(self):
        """Test confidence calculation with model data quality."""
        # High quality data model
        high_quality = GeoHexFeature()
        high_quality.h3_id = "test_high_conf"
        high_quality.city = "surabaya"
        high_quality.pop_density = 12000
        high_quality.income_proxy = 7000000
        high_quality.competitor_count = 2
        high_quality.accessibility_score = 8.0
        high_quality.risk_score = 2.0
        
        # Poor quality data model
        poor_quality = GeoHexFeature()
        poor_quality.h3_id = "test_low_conf"
        poor_quality.city = "surabaya"
        poor_quality.pop_density = 0  # Missing data
        poor_quality.income_proxy = 0  # Missing data
        poor_quality.competitor_count = 0
        poor_quality.accessibility_score = 0.0  # Missing data
        poor_quality.risk_score = 5.0
        
        high_result = ScoringEngine.calculate_score(high_quality, BusinessCategory.COFFEE_SHOP)
        poor_result = ScoringEngine.calculate_score(poor_quality, BusinessCategory.COFFEE_SHOP)
        
        # High quality data should have higher confidence
        assert high_result.confidence > poor_result.confidence
        assert high_result.confidence >= 0.7
        assert poor_result.confidence <= 0.6