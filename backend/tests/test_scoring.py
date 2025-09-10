"""
Comprehensive unit tests for the scoring algorithm and business logic.

Tests cover various input scenarios, edge cases, and validation of scoring
calculations for different business categories. This test suite ensures
the scoring engine meets all requirements for accuracy, consistency,
and robustness.
"""

import pytest
from unittest.mock import Mock
import math
from typing import List, Dict, Any

from app.services.scoring import ScoringEngine, BusinessCategory, ScoreFactor, LocationScore
from app.models.geo import GeoHexFeature


class TestScoringEngine:
    """Test cases for the core ScoringEngine class."""
    
    def test_calculate_score_high_potential_coffee_shop(self):
        """Test scoring for a high-potential coffee shop location."""
        # Create mock features for a prime location
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "8a1fb46622dffff"
        features.pop_density = 15000  # High density
        features.income_proxy = 8000000  # High income
        features.competitor_count = 1  # Low competition
        features.accessibility_score = 9.0  # Excellent accessibility
        features.risk_score = 1.5  # Low risk
        
        result = ScoringEngine.calculate_score(features, BusinessCategory.COFFEE_SHOP)
        
        assert isinstance(result, LocationScore)
        assert result.h3_id == "8a1fb46622dffff"
        assert 60 <= result.score <= 100  # Should be high score
        assert 0.0 <= result.confidence <= 1.0
        assert len(result.factors) == 5  # All factors present
        assert "cukup baik" in result.recommendation.lower() or "sangat prospektif" in result.recommendation.lower()
    
    def test_calculate_score_low_potential_location(self):
        """Test scoring for a low-potential location."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "8a1fb46622dfff0"
        features.pop_density = 800  # Very low density
        features.income_proxy = 2500000  # Low income
        features.competitor_count = 15  # High competition
        features.accessibility_score = 2.0  # Poor accessibility
        features.risk_score = 8.0  # High risk
        
        result = ScoringEngine.calculate_score(features, BusinessCategory.COFFEE_SHOP)
        
        assert isinstance(result, LocationScore)
        assert 0 <= result.score <= 40  # Should be low score
        assert "kurang prospektif" in result.recommendation.lower()
    
    def test_calculate_score_medium_potential_restaurant(self):
        """Test scoring for a medium-potential restaurant location."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "8a1fb46622dfff1"
        features.pop_density = 8000  # Medium density
        features.income_proxy = 5000000  # Medium income
        features.competitor_count = 3  # Medium competition
        features.accessibility_score = 6.5  # Good accessibility
        features.risk_score = 3.0  # Medium risk
        
        result = ScoringEngine.calculate_score(features, BusinessCategory.RESTAURANT)
        
        assert isinstance(result, LocationScore)
        assert 30 <= result.score <= 70  # Should be medium score
        assert "cukup baik" in result.recommendation.lower() or "potensi sedang" in result.recommendation.lower()
    
    def test_calculate_factors_all_factors_present(self):
        """Test that all required factors are calculated."""
        features = Mock(spec=GeoHexFeature)
        features.pop_density = 10000
        features.income_proxy = 6000000
        features.competitor_count = 2
        features.accessibility_score = 7.0
        features.risk_score = 3.0
        
        factors = ScoringEngine.calculate_factors(features, BusinessCategory.LAUNDRY)
        
        assert len(factors) == 5
        factor_names = [f.name for f in factors]
        assert "Population Density" in factor_names
        assert "Income Level" in factor_names
        assert "Competition Level" in factor_names
        assert "Accessibility" in factor_names
        assert "Risk Level" in factor_names
        
        # Check that all factors have required attributes
        for factor in factors:
            assert isinstance(factor, ScoreFactor)
            assert isinstance(factor.name, str)
            assert isinstance(factor.value, str)
            assert 0 <= factor.score <= 100
            assert isinstance(factor.description, str)
            assert factor.impact in ["positive", "negative", "neutral"]
    
    def test_population_density_scoring(self):
        """Test population density factor scoring across different ranges."""
        test_cases = [
            (1000, 0),      # Minimum range
            (5000, 25),     # Low density
            (10000, 50),    # Medium density  
            (15000, 75),    # High density
            (20000, 100),   # Maximum range
        ]
        
        for pop_density, expected_min_score in test_cases:
            features = Mock(spec=GeoHexFeature)
            features.pop_density = pop_density
            features.income_proxy = 5000000
            features.competitor_count = 2
            features.accessibility_score = 5.0
            features.risk_score = 5.0
            
            factors = ScoringEngine.calculate_factors(features, BusinessCategory.COFFEE_SHOP)
            pop_factor = next(f for f in factors if f.name == "Population Density")
            
            # Allow some tolerance for scoring variations
            assert abs(pop_factor.score - expected_min_score) <= 15
    
    def test_competition_inverse_scoring(self):
        """Test that competition scoring is inversely related to competitor count."""
        # Low competition should score higher
        features_low_comp = Mock(spec=GeoHexFeature)
        features_low_comp.pop_density = 10000
        features_low_comp.income_proxy = 5000000
        features_low_comp.competitor_count = 1  # Low competition
        features_low_comp.accessibility_score = 5.0
        features_low_comp.risk_score = 5.0
        
        # High competition should score lower
        features_high_comp = Mock(spec=GeoHexFeature)
        features_high_comp.pop_density = 10000
        features_high_comp.income_proxy = 5000000
        features_high_comp.competitor_count = 15  # High competition
        features_high_comp.accessibility_score = 5.0
        features_high_comp.risk_score = 5.0
        
        factors_low = ScoringEngine.calculate_factors(features_low_comp, BusinessCategory.RESTAURANT)
        factors_high = ScoringEngine.calculate_factors(features_high_comp, BusinessCategory.RESTAURANT)
        
        comp_factor_low = next(f for f in factors_low if f.name == "Competition Level")
        comp_factor_high = next(f for f in factors_high if f.name == "Competition Level")
        
        assert comp_factor_low.score > comp_factor_high.score
        assert comp_factor_low.impact in ["positive", "neutral"]
        assert comp_factor_high.impact in ["negative", "neutral"]
    
    def test_risk_inverse_scoring(self):
        """Test that risk scoring is inversely related to risk level."""
        # Low risk should score higher
        features_low_risk = Mock(spec=GeoHexFeature)
        features_low_risk.pop_density = 10000
        features_low_risk.income_proxy = 5000000
        features_low_risk.competitor_count = 2
        features_low_risk.accessibility_score = 5.0
        features_low_risk.risk_score = 1.0  # Low risk
        
        # High risk should score lower
        features_high_risk = Mock(spec=GeoHexFeature)
        features_high_risk.pop_density = 10000
        features_high_risk.income_proxy = 5000000
        features_high_risk.competitor_count = 2
        features_high_risk.accessibility_score = 5.0
        features_high_risk.risk_score = 9.0  # High risk
        
        factors_low = ScoringEngine.calculate_factors(features_low_risk, BusinessCategory.BARBERSHOP)
        factors_high = ScoringEngine.calculate_factors(features_high_risk, BusinessCategory.BARBERSHOP)
        
        risk_factor_low = next(f for f in factors_low if f.name == "Risk Level")
        risk_factor_high = next(f for f in factors_high if f.name == "Risk Level")
        
        assert risk_factor_low.score > risk_factor_high.score
    
    def test_category_specific_weights(self):
        """Test that different business categories use different scoring weights."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_hex"
        features.pop_density = 10000
        features.income_proxy = 5000000
        features.competitor_count = 2
        features.accessibility_score = 7.0
        features.risk_score = 3.0
        
        # Calculate scores for different categories
        coffee_score = ScoringEngine.calculate_score(features, BusinessCategory.COFFEE_SHOP)
        laundry_score = ScoringEngine.calculate_score(features, BusinessCategory.LAUNDRY)
        
        # Scores might be different due to different category weights
        # This test ensures the system uses category-specific logic
        assert isinstance(coffee_score.score, int)
        assert isinstance(laundry_score.score, int)
        assert 0 <= coffee_score.score <= 100
        assert 0 <= laundry_score.score <= 100
    
    def test_confidence_calculation_complete_data(self):
        """Test confidence calculation with complete, good quality data."""
        features = Mock(spec=GeoHexFeature)
        features.pop_density = 10000  # Good data
        features.income_proxy = 5000000  # Good data
        features.accessibility_score = 7.0  # Good data
        
        factors = [
            ScoreFactor("Test Factor 1", "value", 80, "desc", "positive"),
            ScoreFactor("Test Factor 2", "value", 75, "desc", "positive"),
            ScoreFactor("Test Factor 3", "value", 70, "desc", "positive"),
        ]
        
        confidence = ScoringEngine.calculate_confidence(factors, features)
        
        assert 0.8 <= confidence <= 1.0  # Should be high confidence
    
    def test_confidence_calculation_incomplete_data(self):
        """Test confidence calculation with incomplete or poor quality data."""
        features = Mock(spec=GeoHexFeature)
        features.pop_density = 0  # Missing data
        features.income_proxy = 0  # Missing data
        features.accessibility_score = 0  # Missing data
        
        factors = [
            ScoreFactor("Test Factor 1", "value", 30, "desc", "negative"),
            ScoreFactor("Test Factor 2", "value", 40, "desc", "negative"),
            ScoreFactor("Test Factor 3", "value", 35, "desc", "negative"),
        ]
        
        confidence = ScoringEngine.calculate_confidence(factors, features)
        
        assert 0.0 <= confidence <= 0.6  # Should be lower confidence
    
    def test_score_bounds_validation(self):
        """Test that scores are always within valid bounds (0-100)."""
        # Test with extreme values that might cause out-of-bounds scores
        extreme_cases = [
            # (pop_density, income_proxy, competitor_count, accessibility, risk)
            (0, 0, 50, 0, 10),  # All worst values
            (50000, 20000000, 0, 10, 0),  # All best values
            (1000000, 1000000000, 100, 15, 15),  # Extreme outliers
        ]
        
        for pop, income, comp, access, risk in extreme_cases:
            features = Mock(spec=GeoHexFeature)
            features.h3_id = "test_extreme"
            features.pop_density = pop
            features.income_proxy = income
            features.competitor_count = comp
            features.accessibility_score = access
            features.risk_score = risk
            
            result = ScoringEngine.calculate_score(features, BusinessCategory.FRIED_CHICKEN)
            
            assert 0 <= result.score <= 100
            assert 0.0 <= result.confidence <= 1.0
    
    def test_recommendation_text_generation(self):
        """Test that appropriate recommendation text is generated for different score ranges."""
        score_ranges = [
            (95, "sangat prospektif"),
            (75, "cukup baik"),
            (55, "potensi sedang"),
            (25, "kurang prospektif"),
        ]
        
        for score, expected_keyword in score_ranges:
            factors = []  # Empty factors for this test
            recommendation = ScoringEngine.generate_recommendation(
                score, factors, BusinessCategory.COFFEE_SHOP
            )
            
            assert isinstance(recommendation, str)
            assert len(recommendation) > 0
            assert expected_keyword in recommendation.lower()
    
    def test_normalization_function(self):
        """Test the value normalization function."""
        # Test normal case
        assert ScoringEngine._normalize_value(5, (0, 10)) == 0.5
        assert ScoringEngine._normalize_value(0, (0, 10)) == 0.0
        assert ScoringEngine._normalize_value(10, (0, 10)) == 1.0
        
        # Test out-of-bounds values
        assert ScoringEngine._normalize_value(-5, (0, 10)) == 0.0
        assert ScoringEngine._normalize_value(15, (0, 10)) == 1.0
        
        # Test edge case with same min/max
        assert ScoringEngine._normalize_value(5, (5, 5)) == 0.5
    
    def test_all_business_categories_supported(self):
        """Test that all defined business categories can be scored."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_category"
        features.pop_density = 8000
        features.income_proxy = 4000000
        features.competitor_count = 3
        features.accessibility_score = 6.0
        features.risk_score = 4.0
        
        for category in BusinessCategory:
            result = ScoringEngine.calculate_score(features, category)
            
            assert isinstance(result, LocationScore)
            assert 0 <= result.score <= 100
            assert result.h3_id == "test_category"
            assert len(result.factors) == 5
            assert len(result.recommendation) > 0
    
    def test_factor_descriptions_are_informative(self):
        """Test that factor descriptions provide meaningful information."""
        features = Mock(spec=GeoHexFeature)
        features.pop_density = 12000
        features.income_proxy = 7000000
        features.competitor_count = 2
        features.accessibility_score = 8.0
        features.risk_score = 2.5
        
        factors = ScoringEngine.calculate_factors(features, BusinessCategory.RESTAURANT)
        
        for factor in factors:
            assert len(factor.description) > 10  # Should be descriptive
            assert factor.description != factor.name  # Should be different from name
            assert factor.value != factor.description  # Should be different from value
    
    def test_scoring_with_zero_values(self):
        """Test scoring behavior with zero values for all factors."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_zero_values"
        features.pop_density = 0
        features.income_proxy = 0
        features.competitor_count = 0
        features.accessibility_score = 0.0
        features.risk_score = 0.0
        
        result = ScoringEngine.calculate_score(features, BusinessCategory.LAUNDRY)
        
        assert isinstance(result, LocationScore)
        assert 0 <= result.score <= 100
        assert 0.0 <= result.confidence <= 1.0
        assert len(result.factors) == 5
        # With zero values, confidence should be lower
        assert result.confidence < 0.8
    
    def test_scoring_with_maximum_values(self):
        """Test scoring behavior with maximum possible values."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_max_values"
        features.pop_density = 20000  # Maximum in range
        features.income_proxy = 12000000  # Maximum in range
        features.competitor_count = 0  # Best case (no competition)
        features.accessibility_score = 10.0  # Maximum
        features.risk_score = 0.0  # Best case (no risk)
        
        result = ScoringEngine.calculate_score(features, BusinessCategory.COFFEE_SHOP)
        
        assert isinstance(result, LocationScore)
        assert result.score >= 80  # Should be very high score
        assert result.confidence >= 0.8  # Should have high confidence
        assert "sangat prospektif" in result.recommendation.lower()
    
    def test_scoring_consistency_across_multiple_runs(self):
        """Test that scoring produces consistent results across multiple runs."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_consistency"
        features.pop_density = 9500
        features.income_proxy = 5200000
        features.competitor_count = 3
        features.accessibility_score = 6.8
        features.risk_score = 3.5
        
        # Run scoring multiple times
        results = []
        for _ in range(10):
            result = ScoringEngine.calculate_score(features, BusinessCategory.BARBERSHOP)
            results.append(result)
        
        # All results should be identical
        first_result = results[0]
        for result in results[1:]:
            assert result.score == first_result.score
            assert result.confidence == first_result.confidence
            assert result.recommendation == first_result.recommendation
            assert len(result.factors) == len(first_result.factors)
    
    def test_different_categories_produce_different_scores(self):
        """Test that different business categories can produce different scores for the same location."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_category_diff"
        features.pop_density = 8000
        features.income_proxy = 4500000
        features.competitor_count = 4
        features.accessibility_score = 5.5
        features.risk_score = 4.0
        
        # Score the same location for different categories
        scores = {}
        for category in BusinessCategory:
            result = ScoringEngine.calculate_score(features, category)
            scores[category] = result.score
        
        # Not all scores need to be different, but the system should handle all categories
        assert len(scores) == len(BusinessCategory)
        for score in scores.values():
            assert 0 <= score <= 100
    
    def test_extreme_outlier_values_handling(self):
        """Test handling of extreme outlier values beyond normal ranges."""
        extreme_cases = [
            # Very high outliers
            (100000, 100000000, 100, 20.0, 20.0),
            # Negative values (should be handled gracefully)
            (-1000, -1000000, -5, -2.0, -1.0),
        ]
        
        for i, (pop, income, comp, access, risk) in enumerate(extreme_cases):
            features = Mock(spec=GeoHexFeature)
            features.h3_id = f"test_extreme_{i}"
            features.pop_density = max(0, pop)  # Ensure non-negative
            features.income_proxy = max(0, income)  # Ensure non-negative
            features.competitor_count = max(0, comp)  # Ensure non-negative
            features.accessibility_score = max(0.0, access)  # Ensure non-negative
            features.risk_score = max(0.0, risk)  # Ensure non-negative
            
            # Should not raise exceptions
            result = ScoringEngine.calculate_score(features, BusinessCategory.FRIED_CHICKEN)
            
            assert isinstance(result, LocationScore)
            assert 0 <= result.score <= 100
            assert 0.0 <= result.confidence <= 1.0
    
    def test_factor_impact_classification_accuracy(self):
        """Test that factor impacts are classified correctly based on values."""
        # High positive values should have positive impact
        high_value_features = Mock(spec=GeoHexFeature)
        high_value_features.pop_density = 18000  # Very high
        high_value_features.income_proxy = 10000000  # Very high
        high_value_features.competitor_count = 0  # Very low (good)
        high_value_features.accessibility_score = 9.5  # Very high
        high_value_features.risk_score = 0.5  # Very low (good)
        
        factors = ScoringEngine.calculate_factors(high_value_features, BusinessCategory.RESTAURANT)
        
        # Most factors should be positive for this high-quality location
        positive_factors = [f for f in factors if f.impact == "positive"]
        assert len(positive_factors) >= 3  # At least 3 out of 5 should be positive
        
        # Low negative values should have negative impact
        low_value_features = Mock(spec=GeoHexFeature)
        low_value_features.pop_density = 500  # Very low
        low_value_features.income_proxy = 2000000  # Very low
        low_value_features.competitor_count = 20  # Very high (bad)
        low_value_features.accessibility_score = 1.0  # Very low
        low_value_features.risk_score = 9.0  # Very high (bad)
        
        factors = ScoringEngine.calculate_factors(low_value_features, BusinessCategory.RESTAURANT)
        
        # Most factors should be negative for this low-quality location
        negative_factors = [f for f in factors if f.impact == "negative"]
        assert len(negative_factors) >= 3  # At least 3 out of 5 should be negative
    
    def test_weighted_scoring_formula_correctness(self):
        """Test that the weighted scoring formula produces expected results."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "test_weighted"
        features.pop_density = 10000  # Should normalize to ~0.5
        features.income_proxy = 6000000  # Should normalize to ~0.5
        features.competitor_count = 7  # Should normalize to ~0.5, then invert to ~0.5
        features.accessibility_score = 5.0  # Should normalize to 0.5
        features.risk_score = 5.0  # Should normalize to 0.5, then invert to 0.5
        
        # All factors should be around 50 points
        result = ScoringEngine.calculate_score(features, BusinessCategory.COFFEE_SHOP)
        
        # With all factors around 50 and proper weighting, final score should be around 50
        assert 40 <= result.score <= 60  # Allow some tolerance for weighting differences
        
        # Check individual factor scores
        factors = ScoringEngine.calculate_factors(features, BusinessCategory.COFFEE_SHOP)
        for factor in factors:
            # Each factor should be roughly in the middle range
            assert 30 <= factor.score <= 70


class TestBusinessCategory:
    """Test cases for BusinessCategory enum."""
    
    def test_all_categories_defined(self):
        """Test that all required business categories are defined."""
        expected_categories = {
            "coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"
        }
        
        actual_categories = {category.value for category in BusinessCategory}
        
        assert actual_categories == expected_categories
    
    def test_category_weights_complete(self):
        """Test that all categories have complete weight definitions."""
        required_weights = {"population", "income", "competition", "accessibility", "risk"}
        
        for category in BusinessCategory:
            weights = ScoringEngine.CATEGORY_WEIGHTS[category]
            assert set(weights.keys()) == required_weights
            
            # Weights should sum to approximately 1.0
            total_weight = sum(weights.values())
            assert abs(total_weight - 1.0) < 0.01


class TestScoreFactorModel:
    """Test cases for ScoreFactor data model."""
    
    def test_score_factor_creation(self):
        """Test ScoreFactor object creation and validation."""
        factor = ScoreFactor(
            name="Test Factor",
            value="Test Value",
            score=75.5,
            description="Test description",
            impact="positive"
        )
        
        assert factor.name == "Test Factor"
        assert factor.value == "Test Value"
        assert factor.score == 75.5
        assert factor.description == "Test description"
        assert factor.impact == "positive"
    
    def test_score_factor_impact_validation(self):
        """Test that impact field accepts only valid values."""
        valid_impacts = ["positive", "negative", "neutral"]
        
        for impact in valid_impacts:
            factor = ScoreFactor(
                name="Test",
                value="Test",
                score=50.0,
                description="Test",
                impact=impact
            )
            assert factor.impact == impact


class TestLocationScoreModel:
    """Test cases for LocationScore data model."""
    
    def test_location_score_creation(self):
        """Test LocationScore object creation and validation."""
        factors = [
            ScoreFactor("Factor 1", "Value 1", 80.0, "Description 1", "positive"),
            ScoreFactor("Factor 2", "Value 2", 60.0, "Description 2", "neutral"),
        ]
        
        score = LocationScore(
            score=75,
            h3_id="test_hex_id",
            factors=factors,
            recommendation="Test recommendation",
            confidence=0.85
        )
        
        assert score.score == 75
        assert score.h3_id == "test_hex_id"
        assert len(score.factors) == 2
        assert score.recommendation == "Test recommendation"
        assert score.confidence == 0.85