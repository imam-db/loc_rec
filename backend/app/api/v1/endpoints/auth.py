from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, get_current_active_user
from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.schemas.user import (
    UserCreate, UserResponse, LoginRequest, LoginResponse, 
    Token, UserProfile, QuotaInfo
)
from app.services.auth import AuthService
from app.core.exceptions import AuthenticationError, ValidationError

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_create: UserCreate,
    db: Session = Depends(get_db)
) -> Any:
    """
    Register new user account
    """
    try:
        user = AuthService.create_user(db, user_create)
        return user
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user account"
        )


@router.post("/login", response_model=LoginResponse)
def login(
    login_data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db)
) -> Any:
    """
    User login with email and password
    """
    user = AuthService.authenticate_user(db, login_data.email, login_data.password)
    if not user:
        # Log failed login attempt
        AuthService.log_api_usage(
            db=db,
            user_id=None,
            endpoint="/auth/login",
            success=False,
            error_code="INVALID_CREDENTIALS",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("User-Agent")
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.id,
        expires_delta=access_token_expires
    )
    
    # Log successful login
    AuthService.log_api_usage(
        db=db,
        user_id=user.id,
        endpoint="/auth/login",
        success=True,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("User-Agent")
    )
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=user
    )


@router.post("/login/form", response_model=Token)
def login_form(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    OAuth2 compatible token login (for OpenAPI docs)
    """
    user = AuthService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        # Log failed login attempt
        AuthService.log_api_usage(
            db=db,
            user_id=None,
            endpoint="/auth/login/form",
            success=False,
            error_code="INVALID_CREDENTIALS",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("User-Agent")
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.id,
        expires_delta=access_token_expires
    )
    
    # Log successful login
    AuthService.log_api_usage(
        db=db,
        user_id=user.id,
        endpoint="/auth/login/form",
        success=True,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("User-Agent")
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.get("/me", response_model=UserProfile)
def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get current user profile with quota information
    """
    # Reset quota if needed
    current_user.reset_quota_if_needed()
    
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


@router.get("/quota", response_model=QuotaInfo)
def get_quota_info(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get current user's API quota information
    """
    # Reset quota if needed
    if current_user.reset_quota_if_needed():
        db.commit()
    
    return QuotaInfo(
        current_usage=current_user.api_quota_used,
        quota_limit=current_user.quota_limit,
        quota_remaining=current_user.quota_remaining,
        reset_date=current_user.api_quota_reset,
        subscription_tier=current_user.subscription_tier
    )


@router.post("/logout")
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    User logout (client should discard token)
    """
    # Log logout
    AuthService.log_api_usage(
        db=db,
        user_id=current_user.id,
        endpoint="/auth/logout",
        success=True,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("User-Agent")
    )
    
    return {"message": "Successfully logged out"}


@router.post("/test-token", response_model=UserResponse)
def test_token(
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Test access token validity
    """
    return current_user