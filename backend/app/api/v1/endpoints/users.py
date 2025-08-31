from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_active_user
from app.models.user import User
from app.schemas.user import (
    UserUpdate, UserPasswordUpdate, UserResponse, 
    APIUsageStats, UserProfile
)
from app.services.auth import AuthService
from app.core.exceptions import NotFoundError, ValidationError

router = APIRouter()


@router.get("/profile", response_model=UserProfile)
def get_user_profile(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get detailed user profile information
    """
    # Reset quota if needed
    if current_user.reset_quota_if_needed():
        db.commit()
    
    return UserProfile(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        phone=current_user.phone,
        company=current_user.company,
        business_type=current_user.business_type,
        subscription_tier=current_user.subscription_tier,
        is_active=current_user.is_active,
        is_verified=current_user.is_verified,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
        last_login=current_user.last_login,
        api_quota_used=current_user.api_quota_used,
        api_quota_reset=current_user.api_quota_reset,
        quota_limit=current_user.quota_limit,
        quota_remaining=current_user.quota_remaining
    )


@router.put("/profile", response_model=UserResponse)
def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update user profile information
    """
    try:
        updated_user = AuthService.update_user(db, current_user.id, user_update)
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return updated_user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user profile"
        )


@router.put("/password")
def update_password(
    password_update: UserPasswordUpdate,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update user password
    """
    try:
        success = AuthService.update_password(db, current_user.id, password_update)
        if not success:
            # Log failed password change attempt
            AuthService.log_api_usage(
                db=db,
                user_id=current_user.id,
                endpoint="/users/password",
                success=False,
                error_code="INVALID_CURRENT_PASSWORD",
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("User-Agent")
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        # Log successful password change
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id,
            endpoint="/users/password",
            success=True,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("User-Agent")
        )
        
        return {"message": "Password updated successfully"}
        
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update password"
        )


@router.get("/usage-stats", response_model=APIUsageStats)
def get_usage_statistics(
    days: int = 30,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get user's API usage statistics
    
    Args:
        days: Number of days to look back (default: 30, max: 365)
    """
    # Validate days parameter
    if days < 1 or days > 365:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Days parameter must be between 1 and 365"
        )
    
    try:
        stats = AuthService.get_user_usage_stats(db, current_user.id, days)
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve usage statistics"
        )


@router.delete("/account")
def delete_account(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Deactivate user account (soft delete)
    """
    try:
        # Deactivate account instead of hard delete
        current_user.is_active = False
        db.commit()
        
        # Log account deactivation
        AuthService.log_api_usage(
            db=db,
            user_id=current_user.id,
            endpoint="/users/account",
            success=True,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("User-Agent")
        )
        
        return {"message": "Account deactivated successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate account"
        )