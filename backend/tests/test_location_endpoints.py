"""
Comprehensive tests for location API endpoints.
"""
import pytest
import json
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.geo import GeoHexFeature, HexScore
from app.models.user import User, SubscriptionTier
from app.services.auth import AuthService
from app.schemas.user import UserCreate


class TestLocationScoreEndpoint:
    """Test the /locations/score endpoint."""

    @pytest.fixture
    def authenticated_client(self, client: TestClient, db: Session):
        """Create an authenticated client."""
        # Create test user
        user_data = UserCreate(
            email="test@example.com",
            password="TestPassword123",
            full_name="Test User"
        )
        user = AuthService.create_user(db, user_data)
        
        # Login to get token
        login_response = client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "TestPassword123"
        })
        token = login_response.json()["access_token"]
        
        # Set authorization header
        client.headers.update({"Authorization": f"Bearer {token}"})
        return client, user

    def test_score_endpoint_with_coordinates(self, authenticated_client, db: Session):
        """Test scoring endpoint with valid coordinates."""
        client, user = authenticated_client
        
        # Create sample hex feature
        hex_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=12000,
            income_proxy=6000000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=3.2
        )
        db.add(hex_feature)
        db.commit()
        
        # Test scoring request
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "score" in data
        assert "h3_id" in data
        assert "factors" in data
        assert "recommendation" in data
        assert "confidence" in data
        
        # Check score range
        assert 0 <= data["score"] <= 100
        
        # Check factors structure
        assert len(data["factors"]) == 5
        for factor in data["factors"]:
            assert "name" in factor
            assert "value" in factor
            assert "score" in factor
            assert "description" in factor
            assert "impact" in factor

    def test_score_endpoint_invalid_coordinates(self, authenticated_client):
        """Test scoring endpoint with invalid coordinates."""
        client, user = authenticated_client
        
        # Test with coordinates outside valid range
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": 91.0,  # Invalid latitude
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 422

    def test_score_endpoint_invalid_category(self, authenticated_client):
        """Test scoring endpoint with invalid category."""
        client, user = authenticated_client
        
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "invalid_category"
            }
        )
        
        assert response.status_code == 422

    def test_score_endpoint_without_authentication(self, client: TestClient):
        """Test scoring endpoint without authentication (should still work with limitations)."""
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        # Should work for anonymous users (might have different rate limits)
        assert response.status_code in [200, 429]  # 429 if rate limited

    def test_score_endpoint_quota_exceeded(self, client: TestClient, db: Session):
        """Test scoring endpoint when user quota is exceeded."""
        # Create user with zero quota
        user_data = UserCreate(
            email="quota@example.com",
            password="TestPassword123",
            full_name="Quota Test"
        )
        user = AuthService.create_user(db, user_data)
        
        # Set quota to maximum
        user.api_quota_used = user.quota_limit
        db.commit()
        
        # Login
        login_response = client.post("/api/v1/auth/login", json={
            "email": "quota@example.com",
            "password": "TestPassword123"
        })
        token = login_response.json()["access_token"]
        
        # Try to access endpoint
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 429
        assert "quota exceeded" in response.json()["detail"]["error"].lower()

    def test_score_endpoint_cached_result(self, authenticated_client, db: Session):
        """Test that cached scores are returned when available."""
        client, user = authenticated_client
        
        # Create hex feature and cached score
        hex_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=12000,
            income_proxy=6000000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=3.2
        )
        db.add(hex_feature)
        
        cached_score = HexScore(
            h3_id="882a100855fffff",
            category="coffee_shop",
            score=85.5,
            factors={
                "factors": [
                    {"name": "Population Density", "value": "12,000 people/km²", "score": 80, "description": "Good population density", "impact": "positive"},
                    {"name": "Income Level", "value": "Rp 6,000,000/month", "score": 75, "description": "Moderate income level", "impact": "positive"}
                ],
                "recommendation": "Good location for coffee shop"
            },
            confidence=0.85
        )
        db.add(cached_score)
        db.commit()
        
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,  # Should map to the H3 ID we created
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["score"] == 85  # Should match cached score (rounded)

    def test_score_endpoint_no_data_available(self, authenticated_client):
        """Test scoring endpoint when no data is available for the area."""
        client, user = authenticated_client
        
        # Don't add any hex features to database
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 404
        assert "data unavailable" in response.json()["detail"].lower()


class TestHeatmapEndpoint:
    """Test the /locations/heatmap endpoint."""

    @pytest.fixture
    def sample_hex_scores(self, db: Session):
        """Create sample hex scores for testing."""
        scores = []
        h3_ids = ["882a100855fffff", "882a100856fffff", "882a100857fffff"]
        
        for i, h3_id in enumerate(h3_ids):
            # Create hex feature
            feature = GeoHexFeature(
                h3_id=h3_id,
                city="surabaya",
                geom=None,
                pop_density=10000 + i * 2000,
                income_proxy=5000000 + i * 1000000,
                competitor_count=i + 1,
                accessibility_score=7.0 + i,
                risk_score=3.0 + i
            )
            db.add(feature)
            
            # Create hex score
            score = HexScore(
                h3_id=h3_id,
                category="coffee_shop",
                score=60.0 + i * 10,
                factors={"factors": [], "recommendation": "Test recommendation"},
                confidence=0.8 + i * 0.05
            )
            scores.append(score)
            db.add(score)
        
        db.commit()
        return scores

    def test_heatmap_endpoint(self, client: TestClient, sample_hex_scores):
        """Test heatmap endpoint returns hex scores."""
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"category": "coffee_shop"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "hex_data" in data
        assert "metadata" in data
        assert "top_areas" in data
        
        # Check hex data
        hex_data = data["hex_data"]
        assert len(hex_data) == 3
        
        for hex_item in hex_data:
            assert "h3_id" in hex_item
            assert "score" in hex_item
            assert "confidence" in hex_item
            assert 0 <= hex_item["score"] <= 100

    def test_heatmap_endpoint_invalid_category(self, client: TestClient):
        """Test heatmap endpoint with invalid category."""
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"category": "invalid_category"}
        )
        
        assert response.status_code == 422

    def test_heatmap_endpoint_no_data(self, client: TestClient):
        """Test heatmap endpoint when no data is available."""
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"category": "coffee_shop"}
        )
        
        # Should return empty data structure
        assert response.status_code == 200
        data = response.json()
        assert data["hex_data"] == []
        assert data["top_areas"] == []

    def test_heatmap_endpoint_with_bounds(self, client: TestClient, sample_hex_scores):
        """Test heatmap endpoint with bounding box."""
        response = client.get(
            "/api/v1/locations/heatmap",
            params={
                "category": "coffee_shop",
                "north": -7.0,
                "south": -7.5,
                "east": 113.0,
                "west": 112.0
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "hex_data" in data

    @patch('app.services.cache.get_redis_client')
    def test_heatmap_endpoint_caching(self, mock_redis, client: TestClient, sample_hex_scores):
        """Test that heatmap data is cached."""
        # Mock Redis client
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.get.return_value = None  # Cache miss first
        
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"category": "coffee_shop"}
        )
        
        assert response.status_code == 200
        # Should attempt to set cache
        mock_redis_instance.setex.assert_called()


class TestLocationCompareEndpoint:
    """Test the /locations/compare endpoint."""

    @pytest.fixture
    def sample_locations_data(self, db: Session):
        """Create sample location data for comparison."""
        locations = []
        for i in range(3):
            h3_id = f"882a10085{i}fffff"
            
            # Create hex feature
            feature = GeoHexFeature(
                h3_id=h3_id,
                city="surabaya",
                geom=None,
                pop_density=8000 + i * 3000,
                income_proxy=4000000 + i * 2000000,
                competitor_count=i + 1,
                accessibility_score=6.0 + i,
                risk_score=2.0 + i
            )
            db.add(feature)
            
            locations.append({
                "lat": -7.2575 + i * 0.01,
                "lon": 112.7521 + i * 0.01,
                "h3_id": h3_id
            })
        
        db.commit()
        return locations

    def test_compare_endpoint(self, client: TestClient, sample_locations_data):
        """Test location comparison endpoint."""
        locations = sample_locations_data[:2]  # Compare first two locations
        
        response = client.post(
            "/api/v1/locations/compare",
            json={
                "locations": [
                    {"lat": loc["lat"], "lon": loc["lon"]} for loc in locations
                ],
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "comparisons" in data
        assert len(data["comparisons"]) == 2
        
        for comparison in data["comparisons"]:
            assert "location" in comparison
            assert "score" in comparison
            assert "h3_id" in comparison["score"]
            assert "factors" in comparison["score"]

    def test_compare_endpoint_too_many_locations(self, client: TestClient):
        """Test comparison endpoint with too many locations."""
        locations = [{"lat": -7.2575 + i * 0.01, "lon": 112.7521 + i * 0.01} for i in range(5)]
        
        response = client.post(
            "/api/v1/locations/compare",
            json={
                "locations": locations,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 422

    def test_compare_endpoint_empty_locations(self, client: TestClient):
        """Test comparison endpoint with empty locations."""
        response = client.post(
            "/api/v1/locations/compare",
            json={
                "locations": [],
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 422


class TestMultiBranchEndpoint:
    """Test the /locations/multi-branch endpoint."""

    def test_multi_branch_endpoint(self, client: TestClient):
        """Test multi-branch optimization endpoint."""
        with patch('app.services.optimization.OptimizationService') as mock_service:
            # Mock the optimization service
            mock_instance = mock_service.return_value
            mock_instance.optimize_branch_locations.return_value = {
                "locations": [
                    {"lat": -7.2575, "lon": 112.7521, "score": 85.5, "h3_id": "882a100855fffff"},
                    {"lat": -7.2685, "lon": 112.7631, "score": 78.2, "h3_id": "882a100856fffff"}
                ],
                "total_coverage": 0.75,
                "average_score": 81.85,
                "analysis": "Optimal branch distribution found"
            }
            
            response = client.post(
                "/api/v1/locations/multi-branch",
                json={
                    "category": "coffee_shop",
                    "branch_count": 2,
                    "budget_range": {"min": 500000000, "max": 1000000000},
                    "bounds": {
                        "north": -7.0,
                        "south": -7.5,
                        "east": 113.0,
                        "west": 112.0
                    }
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            
            assert "locations" in data
            assert "total_coverage" in data
            assert "average_score" in data
            assert len(data["locations"]) == 2

    def test_multi_branch_invalid_branch_count(self, client: TestClient):
        """Test multi-branch endpoint with invalid branch count."""
        response = client.post(
            "/api/v1/locations/multi-branch",
            json={
                "category": "coffee_shop",
                "branch_count": 0,  # Invalid
                "budget_range": {"min": 500000000, "max": 1000000000}
            }
        )
        
        assert response.status_code == 422

    def test_multi_branch_too_many_branches(self, client: TestClient):
        """Test multi-branch endpoint with too many branches."""
        response = client.post(
            "/api/v1/locations/multi-branch",
            json={
                "category": "coffee_shop",
                "branch_count": 15,  # Too many
                "budget_range": {"min": 500000000, "max": 1000000000}
            }
        )
        
        assert response.status_code == 422


class TestBusinessRecommendationEndpoint:
    """Test the /locations/suggest endpoint."""

    def test_suggestion_endpoint(self, client: TestClient):
        """Test business recommendation endpoint."""
        with patch('app.services.optimization.OptimizationService') as mock_service:
            # Mock the service
            mock_instance = mock_service.return_value
            mock_instance.get_business_recommendations.return_value = {
                "recommendations": [
                    {
                        "category": "coffee_shop",
                        "score": 85.5,
                        "investment_range": {"min": 300000000, "max": 500000000},
                        "reasoning": "High foot traffic and income levels"
                    },
                    {
                        "category": "laundry",
                        "score": 78.2,
                        "investment_range": {"min": 200000000, "max": 400000000},
                        "reasoning": "Dense residential area with service demand"
                    }
                ],
                "market_analysis": "Strong commercial potential in this area"
            }
            
            response = client.post(
                "/api/v1/locations/suggest",
                json={
                    "lat": -7.2575,
                    "lon": 112.7521,
                    "budget": 500000000,
                    "preferences": {
                        "risk_tolerance": "medium",
                        "investment_horizon": "long_term"
                    }
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            
            assert "recommendations" in data
            assert "market_analysis" in data
            assert len(data["recommendations"]) == 2

    def test_suggestion_invalid_budget(self, client: TestClient):
        """Test suggestion endpoint with invalid budget."""
        response = client.post(
            "/api/v1/locations/suggest",
            json={
                "lat": -7.2575,
                "lon": 112.7521,
                "budget": -100000,  # Invalid negative budget
                "preferences": {}
            }
        )
        
        assert response.status_code == 422

    def test_suggestion_invalid_coordinates(self, client: TestClient):
        """Test suggestion endpoint with invalid coordinates."""
        response = client.post(
            "/api/v1/locations/suggest",
            json={
                "lat": 91.0,  # Invalid latitude
                "lon": 112.7521,
                "budget": 500000000,
                "preferences": {}
            }
        )
        
        assert response.status_code == 422


class TestEndpointSecurity:
    """Test security aspects of location endpoints."""

    def test_sql_injection_protection(self, client: TestClient):
        """Test that endpoints are protected against SQL injection."""
        # Try SQL injection in category parameter
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop'; DROP TABLE users; --"
            }
        )
        
        # Should return validation error, not internal server error
        assert response.status_code == 422

    def test_input_validation(self, client: TestClient):
        """Test input validation on all endpoints."""
        # Test with various invalid inputs
        invalid_inputs = [
            {"lat": "invalid", "lon": 112.7521, "category": "coffee_shop"},
            {"lat": -7.2575, "lon": "invalid", "category": "coffee_shop"},
            {"lat": -7.2575, "lon": 112.7521, "category": ""},
            {"lat": None, "lon": 112.7521, "category": "coffee_shop"},
        ]
        
        for invalid_input in invalid_inputs:
            response = client.get("/api/v1/locations/score", params=invalid_input)
            assert response.status_code == 422

    def test_rate_limiting_headers(self, client: TestClient):
        """Test that rate limiting headers are present."""
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        # Should include rate limiting headers
        assert "X-RateLimit-Limit" in response.headers or response.status_code == 404  # No data case


class TestPerformance:
    """Test performance aspects of location endpoints."""

    def test_response_time_under_threshold(self, client: TestClient, db: Session):
        """Test that responses are returned within acceptable time."""
        import time
        
        # Create sample data
        hex_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=12000,
            income_proxy=6000000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=3.2
        )
        db.add(hex_feature)
        db.commit()
        
        start_time = time.time()
        
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # Should respond within 2 seconds (as per requirements)
        assert response_time < 2.0
        assert response.status_code in [200, 404]  # 404 if no data available

    def test_concurrent_requests(self, client: TestClient, db: Session):
        """Test handling of concurrent requests."""
        import threading
        import time
        
        # Create sample data
        hex_feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=12000,
            income_proxy=6000000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=3.2
        )
        db.add(hex_feature)
        db.commit()
        
        results = []
        
        def make_request():
            response = client.get(
                "/api/v1/locations/score",
                params={
                    "lat": -7.2575,
                    "lon": 112.7521,
                    "category": "coffee_shop"
                }
            )
            results.append(response.status_code)
        
        # Create multiple threads
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
        
        # Start all threads
        start_time = time.time()
        for thread in threads:
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        end_time = time.time()
        
        # Should handle concurrent requests within reasonable time
        assert end_time - start_time < 5.0
        assert len(results) == 5
        # All requests should succeed (or fail consistently)
        assert all(status in [200, 404, 429] for status in results)
