"""
Performance tests for the scoring algorithm.

These tests ensure that the scoring engine performs efficiently
under various load conditions.
"""

import time
import pytest
from unittest.mock import Mock
from app.services.scoring import ScoringEngine, BusinessCategory
from app.models.geo import GeoHexFeature


class TestScoringPerformance:
    """Performance tests for the scoring engine."""
    
    def test_single_scoring_performance(self):
        """Test that single location scoring completes within acceptable time."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "performance_test"
        features.pop_density = 10000
        features.income_proxy = 5000000
        features.competitor_count = 3
        features.accessibility_score = 7.0
        features.risk_score = 3.0
        
        start_time = time.time()
        result = ScoringEngine.calculate_score(features, BusinessCategory.COFFEE_SHOP)
        end_time = time.time()
        
        execution_time = end_time - start_time
        
        # Should complete in under 100ms for a single calculation
        assert execution_time < 0.1
        assert result.score is not None
    
    def test_batch_scoring_performance(self):
        """Test performance when scoring multiple locations."""
        # Create 100 different location features
        locations = []
        for i in range(100):
            features = Mock(spec=GeoHexFeature)
            features.h3_id = f"batch_test_{i}"
            features.pop_density = 5000 + (i * 100)
            features.income_proxy = 3000000 + (i * 50000)
            features.competitor_count = i % 10
            features.accessibility_score = 3.0 + (i % 8)
            features.risk_score = 1.0 + (i % 9)
            locations.append(features)
        
        start_time = time.time()
        
        results = []
        for location in locations:
            result = ScoringEngine.calculate_score(location, BusinessCategory.RESTAURANT)
            results.append(result)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete 100 calculations in under 1 second
        assert execution_time < 1.0
        assert len(results) == 100
        
        # Average time per calculation should be under 10ms
        avg_time_per_calc = execution_time / 100
        assert avg_time_per_calc < 0.01
    
    def test_factor_calculation_performance(self):
        """Test performance of factor calculations specifically."""
        features = Mock(spec=GeoHexFeature)
        features.pop_density = 12000
        features.income_proxy = 6000000
        features.competitor_count = 2
        features.accessibility_score = 8.0
        features.risk_score = 2.5
        
        start_time = time.time()
        
        # Calculate factors 1000 times
        for _ in range(1000):
            factors = ScoringEngine.calculate_factors(features, BusinessCategory.LAUNDRY)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete 1000 factor calculations in under 1 second
        assert execution_time < 1.0
        
        # Verify the last calculation is correct
        assert len(factors) == 5
    
    def test_all_categories_performance(self):
        """Test performance when scoring all business categories for one location."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "all_categories_test"
        features.pop_density = 9000
        features.income_proxy = 4500000
        features.competitor_count = 4
        features.accessibility_score = 6.5
        features.risk_score = 3.8
        
        start_time = time.time()
        
        results = {}
        for category in BusinessCategory:
            result = ScoringEngine.calculate_score(features, category)
            results[category] = result
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete all categories in under 50ms
        assert execution_time < 0.05
        assert len(results) == len(BusinessCategory)
    
    def test_confidence_calculation_performance(self):
        """Test performance of confidence calculations."""
        features = Mock(spec=GeoHexFeature)
        features.pop_density = 8000
        features.income_proxy = 4000000
        features.accessibility_score = 5.5
        
        # Create sample factors
        from app.services.scoring import ScoreFactor
        factors = [
            ScoreFactor("Factor 1", "value", 75.0, "desc", "positive"),
            ScoreFactor("Factor 2", "value", 60.0, "desc", "neutral"),
            ScoreFactor("Factor 3", "value", 80.0, "desc", "positive"),
            ScoreFactor("Factor 4", "value", 45.0, "desc", "negative"),
            ScoreFactor("Factor 5", "value", 70.0, "desc", "positive"),
        ]
        
        start_time = time.time()
        
        # Calculate confidence 10000 times
        for _ in range(10000):
            confidence = ScoringEngine.calculate_confidence(factors, features)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete 10000 confidence calculations in under 1 second
        assert execution_time < 1.0
        
        # Verify the last calculation is reasonable
        assert 0.0 <= confidence <= 1.0
    
    def test_normalization_performance(self):
        """Test performance of value normalization function."""
        start_time = time.time()
        
        # Normalize 100000 values
        for i in range(100000):
            normalized = ScoringEngine._normalize_value(i, (0, 100000))
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete 100000 normalizations in under 1 second
        assert execution_time < 1.0
        
        # Verify the last normalization is correct
        assert 0.0 <= normalized <= 1.0
    
    def test_memory_usage_stability(self):
        """Test that repeated scoring doesn't cause memory leaks."""
        features = Mock(spec=GeoHexFeature)
        features.h3_id = "memory_test"
        features.pop_density = 11000
        features.income_proxy = 5500000
        features.competitor_count = 3
        features.accessibility_score = 7.5
        features.risk_score = 2.8
        
        # Perform many scoring operations
        results = []
        for i in range(1000):
            result = ScoringEngine.calculate_score(features, BusinessCategory.BARBERSHOP)
            # Only keep every 100th result to avoid accumulating too much memory
            if i % 100 == 0:
                results.append(result)
        
        # Should have completed without issues
        assert len(results) == 10
        
        # All results should be consistent (same input = same output)
        first_score = results[0].score
        for result in results:
            assert result.score == first_score
    
    def test_concurrent_scoring_simulation(self):
        """Simulate concurrent scoring requests (sequential execution)."""
        # Create different location scenarios
        scenarios = []
        for i in range(50):
            features = Mock(spec=GeoHexFeature)
            features.h3_id = f"concurrent_test_{i}"
            features.pop_density = 3000 + (i * 200)
            features.income_proxy = 2500000 + (i * 100000)
            features.competitor_count = i % 8
            features.accessibility_score = 2.0 + (i % 9)
            features.risk_score = 1.0 + (i % 8)
            scenarios.append((features, list(BusinessCategory)[i % len(BusinessCategory)]))
        
        start_time = time.time()
        
        results = []
        for features, category in scenarios:
            result = ScoringEngine.calculate_score(features, category)
            results.append(result)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should handle 50 different scenarios in under 500ms
        assert execution_time < 0.5
        assert len(results) == 50
        
        # All results should be valid
        for result in results:
            assert 0 <= result.score <= 100
            assert 0.0 <= result.confidence <= 1.0
            assert len(result.factors) == 5