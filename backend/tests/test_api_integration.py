"""
Comprehensive integration tests for all API endpoints with database interactions.

These tests verify that all API endpoints work correctly with the database,
handle authentication properly, and return expected responses under various
conditions including error scenarios.
"""

import pytest
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List
from unittest.mock import patch, AsyncMock

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.geo import GeoHexFeature, HexScore
from app.models.user import User
from app.services.auth import AuthService
from app.schemas.user import UserCreate


class TestLocationEndpointsIntegration:
    """Integration tests for location-related API endpoints."""
    
    @pytest.fixture
    def sample_hex_data(self, db: Session):
        """Create sample hex data for testing."""
        hex_features = []
        hex_scores = []
        
        # Create test data for Surabaya area
        test_data = [
            {
                "h3_id": "8a1fb46622dffff",
                "lat": -7.2575,
                "lon": 112.7521,
                "pop_density": 12000,
                "income_proxy": 6500000,
                "competitor_count": 2,
                "accessibility_score": 8.0,
                "risk_score": 2.5,
                "expected_score_range": (70, 90)
            },
            {
                "h3_id": "8a1fb46622dff00",
                "lat": -7.2600,
                "lon": 112.7550,
                "pop_density": 5000,
                "income_proxy": 3500000,
                "competitor_count": 8,
                "accessibility_score": 4.0,
                "risk_score": 6.0,
                "expected_score_range": (20, 50)
            },
            {
                "h3_id": "8a1fb46622dff11",
                "lat": -7.2550,
                "lon": 112.7500,
                "pop_density": 15000,
                "income_proxy": 8500000,
                "competitor_count": 1,
                "accessibility_score": 9.5,
                "risk_score": 1.0,
                "expected_score_range": (80, 100)
            }
        ]
        
        for data in test_data:
            # Create hex feature
            hex_feature = GeoHexFeature(
                h3_id=data["h3_id"],
                city="surabaya",
                pop_density=data["pop_density"],
                income_proxy=data["income_proxy"],
                competitor_count=data["competitor_count"],
                accessibility_score=data["accessibility_score"],
                risk_score=data["risk_score"],
                updated_at=datetime.utcnow()
            )
            hex_features.append(hex_feature)
            db.add(hex_feature)
            
            # Create hex scores for different categories
            for category in ["coffee_shop", "restaurant", "laundry"]:
                hex_score = HexScore(
                    h3_id=data["h3_id"],
                    category=category,
                    score=float(sum(data["expected_score_range"]) / 2),
                    factors={
                        "population": {"score": 75, "impact": "positive"},
                        "income": {"score": 80, "impact": "positive"},
                        "competition": {"score": 60, "impact": "negative"}
                    },
                    confidence=0.85,
                    created_at=datetime.utcnow()
                )
                hex_scores.append(hex_score)
                db.add(hex_score)
        
        db.commit()
        return hex_features, hex_scores, test_data

    def test_location_score_endpoint_success(self, authenticated_client, sample_hex_data):
        """Test successful location scoring with valid data."""
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        # Test with high-quality location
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
        
        # Validate response structure
        assert "score" in data
        assert "h3_id" in data
        assert "factors" in data
        assert "recommendation" in data
        assert "confidence" in data
        
        # Validate data types and ranges
        assert isinstance(data["score"], int)
        assert 0 <= data["score"] <= 100
        assert isinstance(data["confidence"], float)
        assert 0.0 <= data["confidence"] <= 1.0
        assert isinstance(data["factors"], list)
        assert len(data["factors"]) == 5
        assert isinstance(data["recommendation"], str)
        assert len(data["recommendation"]) > 0

    def test_location_score_endpoint_all_categories(self, authenticated_client, sample_hex_data):
        """Test location scoring for all supported business categories."""
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        categories = ["coffee_shop", "restaurant", "laundry", "barbershop", "fried_chicken"]
        
        for category in categories:
            response = client.get(
                "/api/v1/locations/score",
                params={
                    "lat": -7.2575,
                    "lon": 112.7521,
                    "category": category
                }
            )
            
            assert response.status_code == 200, f"Failed for category: {category}"
            data = response.json()
            assert 0 <= data["score"] <= 100
            assert len(data["factors"]) == 5

    def test_location_score_endpoint_invalid_coordinates(self, authenticated_client):
        """Test location scoring with invalid coordinates."""
        client, user = authenticated_client
        
        invalid_coords = [
            (91.0, 112.7521),   # Invalid latitude
            (-7.2575, 181.0),   # Invalid longitude
            (200, 300),         # Both invalid
            (-91, -181),        # Both invalid (negative)
        ]
        
        for lat, lon in invalid_coords:
            response = client.get(
                "/api/v1/locations/score",
                params={
                    "lat": lat,
                    "lon": lon,
                    "category": "coffee_shop"
                }
            )
            
            assert response.status_code == 422
            data = response.json()
            assert data["error"]["code"] == "VALIDATION_ERROR"

    def test_location_score_endpoint_invalid_category(self, authenticated_client):
        """Test location scoring with invalid business category."""
        client, user = authenticated_client
        
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "invalid_category"
            }
        )
        
        assert response.status_code == 400
        data = response.json()
        assert data["error"]["code"] == "INVALID_BUSINESS_CATEGORY"
        assert "supported_categories" in data["error"]["details"]

    def test_heatmap_endpoint_success(self, client: TestClient, sample_hex_data):
        """Test successful heatmap data retrieval."""
        hex_features, hex_scores, test_data = sample_hex_data
        
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"category": "coffee_shop"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "city" in data
        assert "category" in data
        assert "hex_scores" in data
        assert "top_areas" in data
        assert "metadata" in data
        
        # Validate data content
        assert data["category"] == "coffee_shop"
        assert isinstance(data["hex_scores"], list)
        assert isinstance(data["top_areas"], list)
        assert len(data["top_areas"]) <= 5  # Should return top 5 areas

    def test_heatmap_endpoint_all_categories(self, client: TestClient, sample_hex_data):
        """Test heatmap endpoint for all business categories."""
        hex_features, hex_scores, test_data = sample_hex_data
        
        categories = ["coffee_shop", "restaurant", "laundry"]
        
        for category in categories:
            response = client.get(
                "/api/v1/locations/heatmap",
                params={"category": category}
            )
            
            assert response.status_code == 200, f"Failed for category: {category}"
            data = response.json()
            assert data["category"] == category

    def test_comparison_endpoint_success(self, authenticated_client, sample_hex_data):
        """Test successful location comparison."""
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        locations = [
            {"lat": -7.2575, "lon": 112.7521},
            {"lat": -7.2600, "lon": 112.7550},
            {"lat": -7.2550, "lon": 112.7500}
        ]
        
        response = client.post(
            "/api/v1/locations/compare",
            json={
                "locations": locations,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "comparisons" in data
        assert "recommended_location" in data
        assert "category" in data
        
        # Should have comparison for each location
        assert len(data["comparisons"]) == 3
        
        # Each comparison should have required fields
        for comparison in data["comparisons"]:
            assert "location" in comparison
            assert "score" in comparison
            assert "factors" in comparison
            assert "pros" in comparison
            assert "cons" in comparison

    def test_comparison_endpoint_too_many_locations(self, authenticated_client):
        """Test comparison endpoint with too many locations."""
        client, user = authenticated_client
        
        # Try to compare 5 locations (max is 3)
        locations = [
            {"lat": -7.2575 + i * 0.01, "lon": 112.7521 + i * 0.01}
            for i in range(5)
        ]
        
        response = client.post(
            "/api/v1/locations/compare",
            json={
                "locations": locations,
                "category": "coffee_shop"
            }
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "too many locations" in data["error"]["message"].lower()

    def test_multi_branch_endpoint_success(self, authenticated_client, sample_hex_data):
        """Test successful multi-branch optimization."""
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        response = client.post(
            "/api/v1/locations/multi-branch",
            json={
                "branch_count": 2,
                "category": "coffee_shop",
                "min_distance_km": 1.5,
                "city": "surabaya"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "branches" in data
        assert "total_coverage_score" in data
        assert "optimization_summary" in data
        
        # Should return requested number of branches or fewer
        assert len(data["branches"]) <= 2
        
        # Each branch should have required fields
        for branch in data["branches"]:
            assert "location" in branch
            assert "score" in branch
            assert "h3_id" in branch
            assert "reasoning" in branch

    def test_business_suggestions_endpoint_success(self, authenticated_client, sample_hex_data):
        """Test successful business suggestions based on budget."""
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        response = client.post(
            "/api/v1/locations/suggest",
            json={
                "budget": 100000000,  # 100 million IDR
                "location": {"lat": -7.2575, "lon": 112.7521}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "recommendations" in data
        assert "budget_category" in data
        assert "location_analysis" in data
        
        # Should have at least 3 recommendations
        assert len(data["recommendations"]) >= 3
        
        # Each recommendation should have required fields
        for rec in data["recommendations"]:
            assert "category" in rec
            assert "estimated_cost" in rec
            assert "expected_roi" in rec
            assert "reasoning" in rec


class TestAuthenticationEndpointsIntegration:
    """Integration tests for authentication endpoints."""
    
    def test_user_registration_success(self, client: TestClient, db: Session):
        """Test successful user registration."""
        user_data = {
            "email": "newuser@example.com",
            "password": "SecurePassword123",
            "full_name": "New User"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        
        # Validate response structure
        assert "user" in data
        assert "access_token" in data
        assert "token_type" in data
        
        # Validate user data
        assert data["user"]["email"] == user_data["email"]
        assert data["user"]["full_name"] == user_data["full_name"]
        assert "id" in data["user"]
        
        # Verify user was created in database
        user = db.query(User).filter(User.email == user_data["email"]).first()
        assert user is not None
        assert user.email == user_data["email"]

    def test_user_registration_duplicate_email(self, client: TestClient, db: Session):
        """Test user registration with duplicate email."""
        # Create first user
        user_data = {
            "email": "duplicate@example.com",
            "password": "SecurePassword123",
            "full_name": "First User"
        }
        
        response1 = client.post("/api/v1/auth/register", json=user_data)
        assert response1.status_code == 201
        
        # Try to create second user with same email
        user_data["full_name"] = "Second User"
        response2 = client.post("/api/v1/auth/register", json=user_data)
        
        assert response2.status_code == 400
        data = response2.json()
        assert "already registered" in data["error"]["message"].lower()

    def test_user_login_success(self, client: TestClient, db: Session):
        """Test successful user login."""
        # Create user first
        user_create = UserCreate(
            email="logintest@example.com",
            password="TestPassword123",
            full_name="Login Test User"
        )
        user = AuthService.create_user(db, user_create)
        
        # Test login
        login_data = {
            "email": "logintest@example.com",
            "password": "TestPassword123"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "access_token" in data
        assert "token_type" in data
        assert "user" in data
        
        # Validate token type
        assert data["token_type"] == "bearer"
        
        # Validate user data
        assert data["user"]["email"] == user.email
        assert data["user"]["id"] == str(user.id)

    def test_user_login_invalid_credentials(self, client: TestClient):
        """Test login with invalid credentials."""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "WrongPassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        data = response.json()
        assert "invalid credentials" in data["error"]["message"].lower()

    def test_protected_endpoint_without_token(self, client: TestClient):
        """Test accessing protected endpoint without authentication token."""
        response = client.get("/api/v1/users/profile")
        
        assert response.status_code == 401
        data = response.json()
        assert "not authenticated" in data["error"]["message"].lower()

    def test_protected_endpoint_with_invalid_token(self, client: TestClient):
        """Test accessing protected endpoint with invalid token."""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/users/profile", headers=headers)
        
        assert response.status_code == 401
        data = response.json()
        assert "invalid token" in data["error"]["message"].lower()

    def test_token_refresh_success(self, authenticated_client):
        """Test successful token refresh."""
        client, user = authenticated_client
        
        response = client.post("/api/v1/auth/refresh")
        
        assert response.status_code == 200
        data = response.json()
        
        # Should return new access token
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"


class TestUserEndpointsIntegration:
    """Integration tests for user management endpoints."""
    
    def test_get_user_profile_success(self, authenticated_client):
        """Test successful user profile retrieval."""
        client, user = authenticated_client
        
        response = client.get("/api/v1/users/profile")
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate profile data
        assert data["email"] == user.email
        assert data["full_name"] == user.full_name
        assert data["subscription_tier"] == user.subscription_tier
        assert "api_quota_used" in data
        assert "created_at" in data

    def test_update_user_profile_success(self, authenticated_client):
        """Test successful user profile update."""
        client, user = authenticated_client
        
        update_data = {
            "full_name": "Updated Name",
            "subscription_tier": "pro"
        }
        
        response = client.put("/api/v1/users/profile", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate updated data
        assert data["full_name"] == update_data["full_name"]
        assert data["subscription_tier"] == update_data["subscription_tier"]

    def test_get_user_usage_stats(self, authenticated_client):
        """Test user usage statistics retrieval."""
        client, user = authenticated_client
        
        response = client.get("/api/v1/users/usage")
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate usage stats structure
        assert "api_calls_today" in data
        assert "api_calls_this_month" in data
        assert "quota_remaining" in data
        assert "subscription_tier" in data

    def test_change_password_success(self, authenticated_client, db: Session):
        """Test successful password change."""
        client, user = authenticated_client
        
        password_data = {
            "current_password": "TestPassword123",
            "new_password": "NewSecurePassword456"
        }
        
        response = client.post("/api/v1/users/change-password", json=password_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Password updated successfully"
        
        # Verify password was actually changed by trying to login with new password
        login_response = client.post("/api/v1/auth/login", json={
            "email": user.email,
            "password": "NewSecurePassword456"
        })
        assert login_response.status_code == 200

    def test_change_password_wrong_current_password(self, authenticated_client):
        """Test password change with wrong current password."""
        client, user = authenticated_client
        
        password_data = {
            "current_password": "WrongPassword",
            "new_password": "NewSecurePassword456"
        }
        
        response = client.post("/api/v1/users/change-password", json=password_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "current password is incorrect" in data["error"]["message"].lower()


class TestAdminEndpointsIntegration:
    """Integration tests for admin endpoints."""
    
    @pytest.fixture
    def admin_user(self, db: Session):
        """Create an admin user for testing."""
        admin_create = UserCreate(
            email="admin@example.com",
            password="AdminPassword123",
            full_name="Admin User"
        )
        admin = AuthService.create_user(db, admin_create)
        admin.subscription_tier = "enterprise"  # Give admin privileges
        db.commit()
        return admin

    @pytest.fixture
    def admin_client(self, client: TestClient, admin_user, db: Session):
        """Create authenticated admin client."""
        login_response = client.post("/api/v1/auth/login", json={
            "email": admin_user.email,
            "password": "AdminPassword123"
        })
        token = login_response.json()["access_token"]
        client.headers.update({"Authorization": f"Bearer {token}"})
        return client, admin_user

    def test_get_system_analytics(self, admin_client, sample_hex_data):
        """Test system analytics retrieval."""
        client, admin = admin_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        response = client.get("/api/v1/admin/analytics")
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate analytics structure
        assert "total_api_calls" in data
        assert "active_users" in data
        assert "popular_categories" in data
        assert "performance_metrics" in data

    def test_trigger_data_refresh(self, admin_client):
        """Test triggering data refresh."""
        client, admin = admin_client
        
        response = client.post("/api/v1/admin/refresh-data")
        
        assert response.status_code == 200
        data = response.json()
        assert "refresh initiated" in data["message"].lower()

    def test_get_system_health_detailed(self, admin_client):
        """Test detailed system health check."""
        client, admin = admin_client
        
        response = client.get("/api/v1/admin/health/detailed")
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate health check structure
        assert "database" in data
        assert "redis" in data
        assert "api_performance" in data
        assert "system_resources" in data


class TestErrorHandlingIntegration:
    """Integration tests for error handling across all endpoints."""
    
    def test_database_connection_error_handling(self, client: TestClient):
        """Test API behavior when database is unavailable."""
        with patch('app.api.deps.get_db') as mock_get_db:
            mock_get_db.side_effect = Exception("Database connection failed")
            
            response = client.get("/api/v1/locations/score", params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            })
            
            assert response.status_code == 500
            data = response.json()
            assert "database" in data["error"]["message"].lower()

    def test_rate_limiting_integration(self, authenticated_client):
        """Test rate limiting across multiple requests."""
        client, user = authenticated_client
        
        # Make multiple rapid requests to trigger rate limiting
        responses = []
        for i in range(20):  # Exceed typical rate limit
            response = client.get("/api/v1/locations/score", params={
                "lat": -7.2575 + i * 0.0001,
                "lon": 112.7521,
                "category": "coffee_shop"
            })
            responses.append(response.status_code)
        
        # Should eventually get rate limited
        assert 429 in responses  # Too Many Requests

    def test_request_validation_errors(self, client: TestClient):
        """Test comprehensive request validation error handling."""
        # Test missing required fields
        response = client.get("/api/v1/locations/score")
        assert response.status_code == 422
        
        # Test invalid data types
        response = client.get("/api/v1/locations/score", params={
            "lat": "invalid",
            "lon": "invalid",
            "category": "coffee_shop"
        })
        assert response.status_code == 422
        
        # Test out of range values
        response = client.get("/api/v1/locations/score", params={
            "lat": 1000,
            "lon": 2000,
            "category": "coffee_shop"
        })
        assert response.status_code == 422

    def test_json_parsing_errors(self, client: TestClient):
        """Test handling of malformed JSON requests."""
        response = client.post(
            "/api/v1/locations/compare",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422
        data = response.json()
        assert "json" in data["error"]["message"].lower()

    def test_method_not_allowed_errors(self, client: TestClient):
        """Test method not allowed error handling."""
        # Try POST on GET-only endpoint
        response = client.post("/api/v1/locations/score")
        assert response.status_code == 405
        
        # Try GET on POST-only endpoint
        response = client.get("/api/v1/locations/compare")
        assert response.status_code == 405

    def test_not_found_errors(self, client: TestClient):
        """Test 404 error handling for non-existent endpoints."""
        response = client.get("/api/v1/nonexistent/endpoint")
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["error"]["message"].lower()


class TestCacheIntegration:
    """Integration tests for caching functionality."""
    
    @pytest.fixture
    def mock_redis_client(self):
        """Mock Redis client for cache testing."""
        mock_redis = AsyncMock()
        mock_redis.get.return_value = None
        mock_redis.setex.return_value = True
        mock_redis.delete.return_value = 1
        mock_redis.ping.return_value = True
        return mock_redis

    def test_heatmap_caching_integration(self, client: TestClient, sample_hex_data, mock_redis_client):
        """Test heatmap data caching integration."""
        hex_features, hex_scores, test_data = sample_hex_data
        
        with patch('app.services.cache.redis_client', mock_redis_client):
            # First request should hit database and cache result
            response1 = client.get("/api/v1/locations/heatmap", params={"category": "coffee_shop"})
            assert response1.status_code == 200
            
            # Verify cache was called
            mock_redis_client.get.assert_called()
            mock_redis_client.setex.assert_called()
            
            # Second request should use cache
            mock_redis_client.get.return_value = json.dumps(response1.json())
            response2 = client.get("/api/v1/locations/heatmap", params={"category": "coffee_shop"})
            assert response2.status_code == 200
            assert response2.json() == response1.json()

    def test_cache_invalidation_integration(self, admin_client, mock_redis_client):
        """Test cache invalidation when data is refreshed."""
        client, admin = admin_client
        
        with patch('app.services.cache.redis_client', mock_redis_client):
            # Trigger data refresh
            response = client.post("/api/v1/admin/refresh-data")
            assert response.status_code == 200
            
            # Verify cache was cleared
            mock_redis_client.delete.assert_called()


class TestDataConsistencyIntegration:
    """Integration tests for data consistency across operations."""
    
    def test_score_consistency_across_endpoints(self, authenticated_client, sample_hex_data):
        """Test that scores are consistent across different endpoints."""
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        # Get score from single point endpoint
        single_response = client.get("/api/v1/locations/score", params={
            "lat": -7.2575,
            "lon": 112.7521,
            "category": "coffee_shop"
        })
        assert single_response.status_code == 200
        single_score = single_response.json()["score"]
        
        # Get score from heatmap endpoint
        heatmap_response = client.get("/api/v1/locations/heatmap", params={"category": "coffee_shop"})
        assert heatmap_response.status_code == 200
        
        # Find matching hex in heatmap data
        heatmap_data = heatmap_response.json()
        matching_hex = None
        for hex_data in heatmap_data["hex_scores"]:
            if hex_data["h3_id"] == single_response.json()["h3_id"]:
                matching_hex = hex_data
                break
        
        # Scores should be consistent (within reasonable tolerance)
        if matching_hex:
            assert abs(single_score - matching_hex["score"]) <= 5

    def test_user_quota_tracking_consistency(self, authenticated_client):
        """Test that user quota tracking is consistent across requests."""
        client, user = authenticated_client
        
        # Get initial quota
        profile_response = client.get("/api/v1/users/profile")
        initial_quota = profile_response.json()["api_quota_used"]
        
        # Make API call that should increment quota
        client.get("/api/v1/locations/score", params={
            "lat": -7.2575,
            "lon": 112.7521,
            "category": "coffee_shop"
        })
        
        # Check quota was incremented
        profile_response = client.get("/api/v1/users/profile")
        new_quota = profile_response.json()["api_quota_used"]
        
        assert new_quota > initial_quota

    def test_concurrent_request_data_consistency(self, authenticated_client, sample_hex_data):
        """Test data consistency under concurrent requests."""
        import threading
        import time
        
        client, user = authenticated_client
        hex_features, hex_scores, test_data = sample_hex_data
        
        results = []
        errors = []
        
        def make_request():
            try:
                response = client.get("/api/v1/locations/score", params={
                    "lat": -7.2575,
                    "lon": 112.7521,
                    "category": "coffee_shop"
                })
                if response.status_code == 200:
                    results.append(response.json()["score"])
                else:
                    errors.append(response.status_code)
            except Exception as e:
                errors.append(str(e))
        
        # Make 10 concurrent requests
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # All successful requests should return the same score
        if results:
            first_score = results[0]
            for score in results[1:]:
                assert score == first_score, "Scores should be consistent across concurrent requests"
        
        # Should have minimal errors
        assert len(errors) <= 2  # Allow for some rate limiting