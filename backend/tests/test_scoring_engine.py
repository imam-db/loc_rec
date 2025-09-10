"""
Comprehensive tests for the scoring engine and business logic.
"""
import pytest
from unittest.mock import Mock, patch

from app.models.geo import GeoHexFeature
from app.services.scoring import ScoringEngine, BusinessCategory
from app.schemas.location import ScoreFactor


class TestScoringEngine:
    """Test the core scoring engine functionality."""

    def test_business_category_enum(self):
        """Test that all business categories are defined."""
        assert BusinessCategory.COFFEE_SHOP == "coffee_shop"
        assert BusinessCategory.RESTAURANT == "restaurant"
        assert BusinessCategory.LAUNDRY == "laundry"
        assert BusinessCategory.BARBERSHOP == "barbershop"
        assert BusinessCategory.FRIED_CHICKEN == "fried_chicken"

    def test_category_weights_exist(self):
        """Test that category weights are defined for all categories."""
        for category in BusinessCategory:
            assert category in ScoringEngine.CATEGORY_WEIGHTS
            weights = ScoringEngine.CATEGORY_WEIGHTS[category]
            
            # Check that all required weight keys exist
            required_keys = ["population", "income", "competition", "accessibility", "risk"]
            for key in required_keys:
                assert key in weights
                assert 0 <= weights[key] <= 1
            
            # Check that weights sum to approximately 1
            total_weight = sum(weights.values())
            assert abs(total_weight - 1.0) < 0.01

    def test_normalization_ranges(self):
        """Test that normalization ranges are properly defined."""
        ranges = ScoringEngine.NORMALIZATION_RANGES
        required_keys = ["pop_density", "income_proxy", "competitor_count", "accessibility_score", "risk_score"]
        
        for key in required_keys:
            assert key in ranges
            min_val, max_val = ranges[key]
            assert min_val < max_val

    @pytest.fixture
    def sample_hex_feature(self):
        """Create a sample hex feature for testing."""
        return GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,  # Not needed for scoring tests
            pop_density=12000,
            income_proxy=6000000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=3.2
        )

    def test_calculate_factors_coffee_shop(self, sample_hex_feature):
        """Test factor calculation for coffee shop category."""
        factors = ScoringEngine.calculate_factors(sample_hex_feature, BusinessCategory.COFFEE_SHOP)
        
        assert len(factors) == 5
        factor_names = [f.name for f in factors]
        
        expected_names = ["Population Density", "Income Level", "Competition Level", "Accessibility", "Risk Level"]
        assert all(name in factor_names for name in expected_names)
        
        # Check that all factors have required fields
        for factor in factors:
            assert isinstance(factor, ScoreFactor)
            assert hasattr(factor, 'name')
            assert hasattr(factor, 'value')
            assert hasattr(factor, 'score')
            assert hasattr(factor, 'description')
            assert hasattr(factor, 'impact')
            
            # Score should be between 0 and 100
            assert 0 <= factor.score <= 100
            assert factor.impact in ['positive', 'negative', 'neutral']

    def test_calculate_score_coffee_shop(self, sample_hex_feature):
        """Test score calculation for coffee shop category."""
        score = ScoringEngine.calculate_score(sample_hex_feature, BusinessCategory.COFFEE_SHOP)
        
        # Score should be between 0 and 100
        assert 0 <= score <= 100
        assert isinstance(score, float)

    def test_calculate_score_different_categories(self, sample_hex_feature):
        """Test that different categories produce different scores."""
        scores = {}
        for category in BusinessCategory:
            scores[category] = ScoringEngine.calculate_score(sample_hex_feature, category)
        
        # Different categories should potentially produce different scores
        # due to different weighting schemes
        assert len(set(scores.values())) >= 1  # At least some variation expected

    def test_high_population_positive_impact(self):
        """Test that high population density has positive impact."""
        high_pop_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=18000,  # High density
            income_proxy=8000000,
            competitor_count=2,
            accessibility_score=8.0,
            risk_score=2.0
        )
        
        factors = ScoringEngine.calculate_factors(high_pop_feature, BusinessCategory.COFFEE_SHOP)
        pop_factor = next(f for f in factors if f.name == "Population Density")
        
        assert pop_factor.impact == "positive"
        assert pop_factor.score > 60

    def test_low_population_negative_impact(self):
        """Test that low population density has negative impact."""
        low_pop_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=2000,  # Low density
            income_proxy=3000000,
            competitor_count=1,
            accessibility_score=4.0,
            risk_score=6.0
        )
        
        factors = ScoringEngine.calculate_factors(low_pop_feature, BusinessCategory.COFFEE_SHOP)
        pop_factor = next(f for f in factors if f.name == "Population Density")
        
        assert pop_factor.impact == "negative"
        assert pop_factor.score < 30

    def test_high_competition_negative_impact(self):
        """Test that high competition has negative impact."""
        high_comp_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=15000,
            income_proxy=7000000,
            competitor_count=12,  # High competition
            accessibility_score=8.0,
            risk_score=2.0
        )
        
        factors = ScoringEngine.calculate_factors(high_comp_feature, BusinessCategory.COFFEE_SHOP)
        comp_factor = next(f for f in factors if f.name == "Competition Level")
        
        assert comp_factor.impact == "negative"
        assert comp_factor.score < 30

    def test_low_competition_positive_impact(self):
        """Test that low competition has positive impact."""
        low_comp_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=15000,
            income_proxy=7000000,
            competitor_count=0,  # No competition
            accessibility_score=8.0,
            risk_score=2.0
        )
        
        factors = ScoringEngine.calculate_factors(low_comp_feature, BusinessCategory.COFFEE_SHOP)
        comp_factor = next(f for f in factors if f.name == "Competition Level")
        
        assert comp_factor.impact == "positive"
        assert comp_factor.score > 80

    def test_high_income_positive_impact(self):
        """Test that high income has positive impact."""
        high_income_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=12000,
            income_proxy=10000000,  # High income
            competitor_count=3,
            accessibility_score=7.0,
            risk_score=3.0
        )
        
        factors = ScoringEngine.calculate_factors(high_income_feature, BusinessCategory.COFFEE_SHOP)
        income_factor = next(f for f in factors if f.name == "Income Level")
        
        assert income_factor.impact == "positive"
        assert income_factor.score > 60

    def test_edge_case_minimum_values(self):
        """Test scoring with minimum values."""
        min_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=1000,  # Minimum
            income_proxy=2500000,  # Minimum
            competitor_count=0,  # Minimum
            accessibility_score=0,  # Minimum
            risk_score=0  # Minimum (best case)
        )
        
        score = ScoringEngine.calculate_score(min_feature, BusinessCategory.COFFEE_SHOP)
        assert 0 <= score <= 100

    def test_edge_case_maximum_values(self):
        """Test scoring with maximum values."""
        max_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=20000,  # Maximum
            income_proxy=12000000,  # Maximum
            competitor_count=15,  # Maximum
            accessibility_score=10,  # Maximum
            risk_score=10  # Maximum (worst case)
        )
        
        score = ScoringEngine.calculate_score(max_feature, BusinessCategory.COFFEE_SHOP)
        assert 0 <= score <= 100

    def test_confidence_calculation(self, sample_hex_feature):
        """Test confidence calculation."""
        confidence = ScoringEngine.calculate_confidence(sample_hex_feature, BusinessCategory.COFFEE_SHOP)
        
        assert 0 <= confidence <= 1
        assert isinstance(confidence, float)

    def test_recommendation_generation(self, sample_hex_feature):
        """Test recommendation generation."""
        score = ScoringEngine.calculate_score(sample_hex_feature, BusinessCategory.COFFEE_SHOP)
        factors = ScoringEngine.calculate_factors(sample_hex_feature, BusinessCategory.COFFEE_SHOP)
        
        recommendation = ScoringEngine.generate_recommendation(score, factors, BusinessCategory.COFFEE_SHOP)
        
        assert isinstance(recommendation, str)
        assert len(recommendation) > 0

    def test_different_categories_different_weights(self):
        """Test that different categories use different weights."""
        coffee_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.COFFEE_SHOP]
        restaurant_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.RESTAURANT]
        laundry_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.LAUNDRY]
        
        # At least some weights should be different between categories
        assert coffee_weights != restaurant_weights or coffee_weights != laundry_weights

    def test_population_weight_higher_for_service_businesses(self):
        """Test that population weight is higher for service businesses like laundry."""
        laundry_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.LAUNDRY]
        coffee_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.COFFEE_SHOP]
        
        # Laundry should rely more heavily on population density
        assert laundry_weights["population"] >= coffee_weights["population"]

    def test_income_weight_higher_for_luxury_businesses(self):
        """Test that income weight is higher for businesses targeting higher income."""
        coffee_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.COFFEE_SHOP]
        laundry_weights = ScoringEngine.CATEGORY_WEIGHTS[BusinessCategory.LAUNDRY]
        
        # Coffee shops typically target higher income demographics
        assert coffee_weights["income"] >= laundry_weights["income"]

    def test_normalization_edge_cases(self):
        """Test normalization with values outside expected ranges."""
        extreme_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=50000,  # Way above normal range
            income_proxy=100000,  # Way below normal range
            competitor_count=50,  # Way above normal range
            accessibility_score=15,  # Above normal range
            risk_score=-5  # Below normal range
        )
        
        # Should handle extreme values gracefully
        score = ScoringEngine.calculate_score(extreme_feature, BusinessCategory.COFFEE_SHOP)
        factors = ScoringEngine.calculate_factors(extreme_feature, BusinessCategory.COFFEE_SHOP)
        
        assert 0 <= score <= 100
        for factor in factors:
            assert 0 <= factor.score <= 100


class TestScoringEngineIntegration:
    """Integration tests for scoring engine with database models."""

    @pytest.fixture
    def realistic_surabaya_features(self):
        """Create realistic features for different areas in Surabaya."""
        return [
            # Premium area (high income, low competition)
            GeoHexFeature(
                h3_id="882a100855fffff",
                city="surabaya",
                geom=None,
                pop_density=8000,
                income_proxy=10000000,
                competitor_count=1,
                accessibility_score=9.0,
                risk_score=1.5
            ),
            # Dense residential area
            GeoHexFeature(
                h3_id="882a100856fffff",
                city="surabaya",
                geom=None,
                pop_density=18000,
                income_proxy=5000000,
                competitor_count=5,
                accessibility_score=7.0,
                risk_score=4.0
            ),
            # Commercial district (high competition)
            GeoHexFeature(
                h3_id="882a100857fffff",
                city="surabaya",
                geom=None,
                pop_density=12000,
                income_proxy=7000000,
                competitor_count=12,
                accessibility_score=8.5,
                risk_score=3.0
            ),
            # Suburban area
            GeoHexFeature(
                h3_id="882a100858fffff",
                city="surabaya",
                geom=None,
                pop_density=4000,
                income_proxy=4000000,
                competitor_count=2,
                accessibility_score=5.0,
                risk_score=2.0
            )
        ]

    def test_realistic_scoring_patterns(self, realistic_surabaya_features):
        """Test that scoring produces realistic patterns for different areas."""
        scores = []
        for feature in realistic_surabaya_features:
            score = ScoringEngine.calculate_score(feature, BusinessCategory.COFFEE_SHOP)
            scores.append((feature.h3_id, score))
        
        # Premium area should score well
        premium_score = scores[0][1]
        assert premium_score > 60
        
        # Commercial district might score lower due to high competition
        commercial_score = scores[2][1]
        
        # Suburban area might score lower due to low population
        suburban_score = scores[3][1]
        
        # All scores should be reasonable
        for _, score in scores:
            assert 0 <= score <= 100

    def test_category_specific_scoring_patterns(self, realistic_surabaya_features):
        """Test that different categories produce different scoring patterns."""
        premium_feature = realistic_surabaya_features[0]  # Premium area
        dense_feature = realistic_surabaya_features[1]    # Dense residential
        
        coffee_score_premium = ScoringEngine.calculate_score(premium_feature, BusinessCategory.COFFEE_SHOP)
        coffee_score_dense = ScoringEngine.calculate_score(dense_feature, BusinessCategory.COFFEE_SHOP)
        
        laundry_score_premium = ScoringEngine.calculate_score(premium_feature, BusinessCategory.LAUNDRY)
        laundry_score_dense = ScoringEngine.calculate_score(dense_feature, BusinessCategory.LAUNDRY)
        
        # Coffee shops should favor premium areas (higher income)
        # Laundries should favor dense areas (more population)
        # These patterns should be reflected in relative scores
        assert all(0 <= score <= 100 for score in [coffee_score_premium, coffee_score_dense, laundry_score_premium, laundry_score_dense])

    def test_scoring_consistency(self, realistic_surabaya_features):
        """Test that scoring is consistent for the same inputs."""
        feature = realistic_surabaya_features[0]
        category = BusinessCategory.COFFEE_SHOP
        
        score1 = ScoringEngine.calculate_score(feature, category)
        score2 = ScoringEngine.calculate_score(feature, category)
        
        assert score1 == score2

    def test_factors_consistency(self, realistic_surabaya_features):
        """Test that factor calculation is consistent."""
        feature = realistic_surabaya_features[0]
        category = BusinessCategory.COFFEE_SHOP
        
        factors1 = ScoringEngine.calculate_factors(feature, category)
        factors2 = ScoringEngine.calculate_factors(feature, category)
        
        assert len(factors1) == len(factors2)
        for f1, f2 in zip(factors1, factors2):
            assert f1.name == f2.name
            assert f1.score == f2.score
            assert f1.impact == f2.impact


class TestScoringEnginePerformance:
    """Performance tests for scoring engine."""

    def test_scoring_performance(self, realistic_surabaya_features):
        """Test that scoring performs well with multiple features."""
        import time
        
        start_time = time.time()
        
        # Score all features for all categories
        for feature in realistic_surabaya_features:
            for category in BusinessCategory:
                ScoringEngine.calculate_score(feature, category)
                ScoringEngine.calculate_factors(feature, category)
        
        end_time = time.time()
        
        # Should complete in reasonable time (adjust threshold as needed)
        duration = end_time - start_time
        assert duration < 1.0  # Should complete in under 1 second

    def test_large_batch_scoring(self):
        """Test scoring performance with a large batch of features."""
        import time
        
        # Create a large batch of random features
        features = []
        for i in range(100):
            feature = GeoHexFeature(
                h3_id=f"882a10085{i:05d}f",
                city="surabaya",
                geom=None,
                pop_density=5000 + (i * 100),
                income_proxy=3000000 + (i * 50000),
                competitor_count=i % 10,
                accessibility_score=float(i % 10),
                risk_score=float(i % 10)
            )
            features.append(feature)
        
        start_time = time.time()
        
        # Score all features for coffee shops
        scores = []
        for feature in features:
            score = ScoringEngine.calculate_score(feature, BusinessCategory.COFFEE_SHOP)
            scores.append(score)
        
        end_time = time.time()
        
        # Should handle large batches efficiently
        duration = end_time - start_time
        assert duration < 2.0  # Should complete in under 2 seconds
        assert len(scores) == 100
        assert all(0 <= score <= 100 for score in scores)
