from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Date, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class SubscriptionTier(str, enum.Enum):
    FREE = "free"
    PRO = "pro"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    
    # Subscription and quota management
    subscription_tier = Column(
        String(20), 
        default="free", 
        nullable=False
    )
    api_quota_used = Column(Integer, default=0, nullable=False)
    api_quota_reset = Column(Date, default=date.today, nullable=False)
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Additional profile fields
    phone = Column(String(20), nullable=True)
    company = Column(String(255), nullable=True)
    business_type = Column(String(100), nullable=True)
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, tier={self.subscription_tier})>"
    
    @property
    def quota_limit(self) -> int:
        """Get API quota limit based on subscription tier"""
        quota_limits = {
            SubscriptionTier.FREE: 5,
            SubscriptionTier.PRO: 500,
            SubscriptionTier.BUSINESS: 2000,
            SubscriptionTier.ENTERPRISE: 10000
        }
        return quota_limits.get(self.subscription_tier, 5)
    
    @property
    def quota_remaining(self) -> int:
        """Get remaining API quota for current period"""
        return max(0, self.quota_limit - self.api_quota_used)
    
    @property
    def has_quota(self) -> bool:
        """Check if user has remaining API quota"""
        return self.quota_remaining > 0
    
    def reset_quota_if_needed(self) -> bool:
        """Reset quota if it's a new month. Returns True if reset occurred."""
        today = date.today()
        if self.api_quota_reset < today:
            self.api_quota_used = 0
            self.api_quota_reset = today
            return True
        return False
    
    def increment_quota_usage(self) -> bool:
        """Increment API usage. Returns True if successful, False if quota exceeded."""
        if not self.has_quota:
            return False
        self.api_quota_used += 1
        return True


class APIUsage(Base):
    __tablename__ = "api_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=True, index=True)  # Nullable for anonymous usage
    endpoint = Column(String(255), nullable=False, index=True)
    method = Column(String(10), nullable=False, default="GET")
    status_code = Column(Integer, nullable=False, default=200)
    
    # Request details
    lat = Column(String(20), nullable=True)  # Store as string for privacy
    lon = Column(String(20), nullable=True)
    category = Column(String(100), nullable=True)
    
    # Response details
    response_time_ms = Column(Integer, nullable=True)
    success = Column(Boolean, default=True, nullable=False)
    error_code = Column(String(50), nullable=True)
    
    # Metadata
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(Text, nullable=True)
    correlation_id = Column(String(100), nullable=True, index=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<APIUsage(id={self.id}, user_id={self.user_id}, endpoint={self.endpoint})>"