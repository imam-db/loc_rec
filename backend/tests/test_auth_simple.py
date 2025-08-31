import pytest
from datetime import date
from app.models.user import User, SubscriptionTier
from app.services.auth import AuthService
from app.schemas.user import UserCreate, UserUpdate, UserPasswordUpdate
from app.core.security import verify_password, get_password_hash, create_access_token, verify_token


def test_password_hashing():
    """Test password hashing and verification"""
    password = "TestPassword123"
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("WrongPassword", hashed)


def test_jwt_token_creation_and_verification():
    """Test JWT token creation and verification"""
    from uuid import uuid4
    
    user_id = uuid4()
    token = create_access_token(user_id)
    
    assert token is not None
    assert isinstance(token, str)
    
    # Verify token
    token_data = verify_token(token)
    assert token_data is not None
    assert token_data.user_id == user_id


def test_invalid_jwt_token():
    """Test verification of invalid JWT token"""
    invalid_token = "invalid.jwt.token"
    token_data = verify_token(invalid_token)
    assert token_data is None


def test_user_model_properties():
    """Test User model properties and methods"""
    from uuid import uuid4
    
    user = User(
        id=uuid4(),
        email="test@example.com",
        password_hash=get_password_hash("password123"),
        subscription_tier=SubscriptionTier.FREE,
        api_quota_used=3,
        api_quota_reset=date.today()
    )
    
    # Test quota properties
    assert user.quota_limit == 5  # Free tier limit
    assert user.quota_remaining == 2  # 5 - 3
    assert user.has_quota == True
    
    # Test quota increment
    assert user.increment_quota_usage() == True
    assert user.api_quota_used == 4
    assert user.quota_remaining == 1
    
    # Test quota exhaustion
    user.api_quota_used = 5
    assert user.has_quota == False
    assert user.increment_quota_usage() == False


def test_user_model_different_tiers():
    """Test quota limits for different subscription tiers"""
    from uuid import uuid4
    
    # Pro tier
    pro_user = User(
        id=uuid4(),
        email="pro@example.com",
        subscription_tier=SubscriptionTier.PRO,
        api_quota_used=0
    )
    assert pro_user.quota_limit == 500
    
    # Business tier
    business_user = User(
        id=uuid4(),
        email="business@example.com",
        subscription_tier=SubscriptionTier.BUSINESS,
        api_quota_used=0
    )
    assert business_user.quota_limit == 2000
    
    # Enterprise tier
    enterprise_user = User(
        id=uuid4(),
        email="enterprise@example.com",
        subscription_tier=SubscriptionTier.ENTERPRISE,
        api_quota_used=0
    )
    assert enterprise_user.quota_limit == 10000


def test_user_schema_validation():
    """Test user schema validation"""
    # Valid user creation
    valid_user = UserCreate(
        email="test@example.com",
        password="ValidPassword123",
        full_name="Test User"
    )
    assert valid_user.email == "test@example.com"
    assert valid_user.password == "ValidPassword123"
    
    # Test password validation
    with pytest.raises(ValueError, match="Password must contain at least one uppercase letter"):
        UserCreate(
            email="test@example.com",
            password="invalidpassword123"  # No uppercase
        )
    
    with pytest.raises(ValueError, match="Password must contain at least one lowercase letter"):
        UserCreate(
            email="test@example.com",
            password="INVALIDPASSWORD123"  # No lowercase
        )
    
    with pytest.raises(ValueError, match="Password must contain at least one digit"):
        UserCreate(
            email="test@example.com",
            password="InvalidPassword"  # No digit
        )
    
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        UserCreate(
            email="test@example.com",
            password="Short1"  # Too short
        )


def test_user_update_schema():
    """Test user update schema"""
    update_data = UserUpdate(
        full_name="Updated Name",
        company="New Company",
        business_type="coffee_shop"
    )
    
    assert update_data.full_name == "Updated Name"
    assert update_data.company == "New Company"
    assert update_data.business_type == "coffee_shop"


def test_password_update_schema():
    """Test password update schema validation"""
    # Valid password update
    valid_update = UserPasswordUpdate(
        current_password="OldPassword123",
        new_password="NewPassword456"
    )
    assert valid_update.current_password == "OldPassword123"
    assert valid_update.new_password == "NewPassword456"
    
    # Invalid new password
    with pytest.raises(ValueError, match="Password must contain at least one uppercase letter"):
        UserPasswordUpdate(
            current_password="OldPassword123",
            new_password="newpassword456"  # No uppercase
        )