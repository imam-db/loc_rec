from datetime import datetime, date, timedelta
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.models.user import User, APIUsage, SubscriptionTier
from app.schemas.user import UserCreate, UserUpdate, UserPasswordUpdate, APIUsageStats
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.exceptions import AuthenticationError, ValidationError, NotFoundError


class AuthService:
    """Service class for authentication and user management"""
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """
        Authenticate user with email and password
        
        Args:
            db: Database session
            email: User email
            password: Plain text password
            
        Returns:
            User object if authentication successful, None otherwise
        """
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        if not user.is_active:
            return None
        if not verify_password(password, user.password_hash):
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        return user
    
    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """
        Create new user account
        
        Args:
            db: Database session
            user_create: User creation data
            
        Returns:
            Created user object
            
        Raises:
            ValidationError: If email already exists
        """
        # Check if email already exists
        existing_user = db.query(User).filter(User.email == user_create.email).first()
        if existing_user:
            raise ValidationError("Email already registered")
        
        # Create new user
        hashed_password = get_password_hash(user_create.password)
        db_user = User(
            email=user_create.email,
            password_hash=hashed_password,
            full_name=user_create.full_name,
            phone=user_create.phone,
            company=user_create.company,
            business_type=user_create.business_type,
            subscription_tier=SubscriptionTier.FREE,
            api_quota_used=0,
            api_quota_reset=date.today()
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: UUID) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def update_user(db: Session, user_id: UUID, user_update: UserUpdate) -> Optional[User]:
        """
        Update user profile
        
        Args:
            db: Database session
            user_id: User UUID
            user_update: Update data
            
        Returns:
            Updated user object or None if not found
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def update_password(db: Session, user_id: UUID, password_update: UserPasswordUpdate) -> bool:
        """
        Update user password
        
        Args:
            db: Database session
            user_id: User UUID
            password_update: Password update data
            
        Returns:
            True if successful, False if current password is wrong
            
        Raises:
            NotFoundError: If user not found
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("User not found")
        
        # Verify current password
        if not verify_password(password_update.current_password, user.password_hash):
            return False
        
        # Update password
        user.password_hash = get_password_hash(password_update.new_password)
        user.updated_at = datetime.utcnow()
        db.commit()
        
        return True
    
    @staticmethod
    def check_and_update_quota(db: Session, user_id: UUID) -> bool:
        """
        Check if user has quota and increment usage
        
        Args:
            db: Database session
            user_id: User UUID
            
        Returns:
            True if quota available and incremented, False if quota exceeded
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        # Reset quota if needed (new month)
        user.reset_quota_if_needed()
        
        # Check and increment quota
        if user.increment_quota_usage():
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def log_api_usage(
        db: Session,
        user_id: Optional[UUID],
        endpoint: str,
        lat: Optional[str] = None,
        lon: Optional[str] = None,
        category: Optional[str] = None,
        response_time_ms: Optional[int] = None,
        success: bool = True,
        error_code: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> APIUsage:
        """
        Log API usage for analytics and monitoring
        
        Args:
            db: Database session
            user_id: User UUID (None for anonymous)
            endpoint: API endpoint called
            lat: Latitude (anonymized)
            lon: Longitude (anonymized)
            category: Business category
            response_time_ms: Response time in milliseconds
            success: Whether request was successful
            error_code: Error code if failed
            ip_address: Client IP address
            user_agent: Client user agent
            
        Returns:
            Created APIUsage record
        """
        usage = APIUsage(
            user_id=user_id,
            endpoint=endpoint,
            lat=lat,
            lon=lon,
            category=category,
            response_time_ms=response_time_ms,
            success=success,
            error_code=error_code,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        db.add(usage)
        db.commit()
        db.refresh(usage)
        
        return usage
    
    @staticmethod
    def get_user_usage_stats(db: Session, user_id: UUID, days: int = 30) -> APIUsageStats:
        """
        Get user API usage statistics
        
        Args:
            db: Database session
            user_id: User UUID
            days: Number of days to look back
            
        Returns:
            Usage statistics
        """
        from_date = datetime.utcnow() - timedelta(days=days)
        
        # Get basic stats
        usage_query = db.query(APIUsage).filter(
            and_(
                APIUsage.user_id == user_id,
                APIUsage.created_at >= from_date
            )
        )
        
        total_requests = usage_query.count()
        successful_requests = usage_query.filter(APIUsage.success == True).count()
        failed_requests = total_requests - successful_requests
        
        # Average response time
        avg_response_time = db.query(func.avg(APIUsage.response_time_ms)).filter(
            and_(
                APIUsage.user_id == user_id,
                APIUsage.created_at >= from_date,
                APIUsage.response_time_ms.isnot(None)
            )
        ).scalar() or 0.0
        
        # Most used endpoint
        most_used = db.query(
            APIUsage.endpoint,
            func.count(APIUsage.endpoint).label('count')
        ).filter(
            and_(
                APIUsage.user_id == user_id,
                APIUsage.created_at >= from_date
            )
        ).group_by(APIUsage.endpoint).order_by(func.count(APIUsage.endpoint).desc()).first()
        
        most_used_endpoint = most_used.endpoint if most_used else None
        
        # Requests by day
        daily_stats = db.query(
            func.date(APIUsage.created_at).label('date'),
            func.count(APIUsage.id).label('count')
        ).filter(
            and_(
                APIUsage.user_id == user_id,
                APIUsage.created_at >= from_date
            )
        ).group_by(func.date(APIUsage.created_at)).all()
        
        requests_by_day = {str(stat.date): stat.count for stat in daily_stats}
        
        return APIUsageStats(
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_response_time_ms=float(avg_response_time),
            most_used_endpoint=most_used_endpoint,
            requests_by_day=requests_by_day
        )