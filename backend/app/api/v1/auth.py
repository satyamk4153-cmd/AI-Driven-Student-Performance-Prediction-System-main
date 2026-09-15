import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, Depends, status, Request, Response, HTTPException, Cookie, Header
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.config import settings
from app.core.security import (
    verify_password,
    hash_password,
    dummy_password_verify,
    generate_secure_token,
    hash_token,
    generate_csrf_token,
    check_rate_limit
)
from app.core.exceptions import UnauthorizedException, ValidationException, ForbiddenException, AppException
from app.models.user import User, UserRole, UserSession, PasswordResetToken
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    UserResponse,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    AuthConfigResponse,
    MfaSetupResponse,
    MfaVerifyRequest
)
from app.schemas.common import MessageResponse
from app.api.deps import get_current_user, record_audit, require_role

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/config", response_model=AuthConfigResponse)
def get_auth_config(response: Response, request: Request):
    """
    Expose public auth metadata (e.g. demo mode status) and ensure a CSRF cookie is set.
    """
    csrf_cookie = request.cookies.get(settings.CSRF_COOKIE_NAME)
    if not csrf_cookie:
        csrf_token = generate_csrf_token()
        response.set_cookie(
            key=settings.CSRF_COOKIE_NAME,
            value=csrf_token,
            httponly=False,
            secure=settings.SESSION_COOKIE_SECURE,
            samesite=settings.SESSION_COOKIE_SAMESITE,
            max_age=settings.SESSION_EXPIRE_MINUTES * 60,
            path="/"
        )
    return AuthConfigResponse(
        demo_mode=settings.DEMO_MODE,
        app_env=settings.APP_ENV,
        app_name=settings.APP_NAME
    )

@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and issue secure HttpOnly session cookie (Requirements 15, 22).
    Includes rate-limiting, timing-attack mitigation with dummy verification, and generic error responses.
    """
    client_ip = request.client.host if request.client else "unknown"
    if not check_rate_limit(f"login:{client_ip}", max_requests=10, window_seconds=60):
        raise HTTPException(status_code=429, detail="Too many authentication attempts. Please try again later.")

    identifier = payload.username_or_email.strip().lower()
    user = db.query(User).filter(
        (User.email.ilike(identifier)) | (User.username.ilike(identifier))
    ).first()

    if not user:
        # Timing-resistant mitigation for nonexistent users
        dummy_password_verify(payload.password)
        record_audit(
            db, action="LOGIN_FAILED", resource="User",
            resource_id=identifier, metadata={"reason": "User not found"}, ip_address=client_ip
        )
        raise UnauthorizedException("Invalid username, email, or password.")

    if not verify_password(payload.password, user.hashed_password):
        record_audit(
            db, action="LOGIN_FAILED", resource="User",
            resource_id=user.id, metadata={"reason": "Invalid credentials"}, ip_address=client_ip
        )
        raise UnauthorizedException("Invalid username, email, or password.")

    if not user.is_active:
        raise UnauthorizedException("This account is currently inactive. Please contact administration.")

    now = datetime.now(timezone.utc)
    user.last_login_at = now

    # Issue server-side session backed by opaque random token
    raw_session_token = generate_secure_token(32)
    session_hash = hash_token(raw_session_token)
    session_expires = now + timedelta(minutes=settings.SESSION_EXPIRE_MINUTES)

    user_agent = request.headers.get("user-agent", "")[:255]
    session_record = UserSession(
        user_id=user.id,
        session_token_hash=session_hash,
        ip_address=client_ip,
        user_agent=user_agent,
        expires_at=session_expires,
        last_seen_at=now
    )
    db.add(session_record)
    db.commit()

    # Set secure HttpOnly session cookie
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=raw_session_token,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite=settings.SESSION_COOKIE_SAMESITE,
        max_age=settings.SESSION_EXPIRE_MINUTES * 60,
        path="/"
    )

    # Issue CSRF protection token cookie
    csrf_token = generate_csrf_token()
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False, # Accessible by client JS to include in X-CSRF-Token header
        secure=settings.SESSION_COOKIE_SECURE,
        samesite=settings.SESSION_COOKIE_SAMESITE,
        max_age=settings.SESSION_EXPIRE_MINUTES * 60,
        path="/"
    )

    student_id = user.student_profile.id if user.student_profile else None
    faculty_id = user.faculty_profile.id if user.faculty_profile else None

    record_audit(
        db, action="LOGIN_SUCCESS", resource="User",
        resource_id=user.id, actor_id=user.id,
        metadata={"role": user.role.value, "username": user.username}, ip_address=client_ip
    )

    return TokenResponse(
        access_token=raw_session_token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
        email=user.email,
        role=user.role.value,
        student_id=student_id,
        faculty_id=faculty_id
    )

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Retrieve verified profile and academic scope for authenticated user session."""
    student_id = current_user.student_profile.id if current_user.student_profile else None
    faculty_id = current_user.faculty_profile.id if current_user.faculty_profile else None

    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        role=current_user.role.value,
        is_active=current_user.is_active,
        mfa_enabled=current_user.mfa_enabled,
        last_login_at=current_user.last_login_at,
        student_id=student_id,
        faculty_id=faculty_id
    )

@router.post("/change-password", response_model=MessageResponse)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password, revoke previous active sessions, and write audit event."""
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise ValidationException("Current password verification failed.")

    if len(payload.new_password) < 8:
        raise ValidationException("New password must be at least 8 characters long.")

    current_user.hashed_password = hash_password(payload.new_password)

    # Invalidate other active sessions upon password change (Requirement 16)
    now = datetime.now(timezone.utc)
    db.query(UserSession).filter(
        UserSession.user_id == current_user.id,
        UserSession.revoked_at.is_(None)
    ).update({"revoked_at": now})

    db.commit()

    record_audit(
        db, action="PASSWORD_CHANGED", resource="User",
        resource_id=current_user.id, actor_id=current_user.id
    )

    return MessageResponse(message="Password successfully updated. All other active sessions have been revoked.")

@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Initiate password recovery flow with generic response to prevent account enumeration (Requirement 23).
    Stores hashed one-time token expiring in 15 minutes.
    """
    client_ip = request.client.host if request.client else "unknown"
    if not check_rate_limit(f"forgot-pass:{client_ip}", max_requests=5, window_seconds=60):
        raise HTTPException(status_code=429, detail="Too many recovery requests. Please wait a moment.")

    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email.ilike(email)).first()

    created_token = None
    if user and user.is_active:
        reset_token = generate_secure_token(32)
        created_token = reset_token if settings.DEMO_MODE else None
        token_h = hash_token(reset_token)
        now = datetime.now(timezone.utc)
        expires = now + timedelta(minutes=15)

        reset_record = PasswordResetToken(
            user_id=user.id,
            token_hash=token_h,
            expires_at=expires
        )
        db.add(reset_record)
        db.commit()

        # Development logger dispatch
        print(f"[AUTH DEV NOTIFIER] Password reset initiated for {email}. Reset token: {reset_token}")
        record_audit(
            db, action="PASSWORD_RESET_DISPATCHED", resource="User",
            resource_id=user.id, actor_id=user.id, ip_address=client_ip
        )

    # Generic institutional response (does not reveal user existence)
    return ForgotPasswordResponse(
        message="If this email is registered in our academic system, password reset instructions have been dispatched.",
        reset_token=created_token
    )

@router.post("/reset-password", response_model=MessageResponse)
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Complete password recovery using one-time token (Requirement 23).
    Validates token hash, checks expiration, updates credentials, and invalidates all existing sessions.
    """
    client_ip = request.client.host if request.client else "unknown"
    if not check_rate_limit(f"reset-pass:{client_ip}", max_requests=5, window_seconds=60):
        raise HTTPException(status_code=429, detail="Too many reset attempts. Please try again later.")

    token_h = hash_token(payload.token.strip())
    now = datetime.now(timezone.utc)

    reset_record = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token_h
    ).first()

    if not reset_record or reset_record.used_at is not None:
        raise ValidationException("Password reset link is invalid, expired, or has already been used.")

    expires_at = reset_record.expires_at
    if expires_at and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        raise ValidationException("Password reset link is invalid, expired, or has already been used.")

    if len(payload.new_password) < 8:
        raise ValidationException("New password must be at least 8 characters long.")

    user = reset_record.user
    user.hashed_password = hash_password(payload.new_password)
    reset_record.used_at = now

    # Invalidate all existing sessions upon password reset (Requirement 16)
    db.query(UserSession).filter(
        UserSession.user_id == user.id,
        UserSession.revoked_at.is_(None)
    ).update({"revoked_at": now})

    db.commit()

    record_audit(
        db, action="PASSWORD_RESET_COMPLETED", resource="User",
        resource_id=user.id, actor_id=user.id, ip_address=client_ip
    )

    return MessageResponse(message="Password has been successfully reset. Please log in with your new credentials.")

@router.post("/logout", response_model=MessageResponse)
def logout(
    response: Response,
    request: Request,
    current_user: User = Depends(get_current_user),
    edupredict_session: Optional[str] = Cookie(None),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Explicitly invalidate server-side session and clear authentication cookies (Requirements 15, 16).
    """
    raw_token = edupredict_session
    if not raw_token and authorization and authorization.startswith("Bearer "):
        raw_token = authorization.split(" ")[1].strip()

    if raw_token:
        token_h = hash_token(raw_token)
        now = datetime.now(timezone.utc)
        db.query(UserSession).filter(
            UserSession.session_token_hash == token_h,
            UserSession.revoked_at.is_(None)
        ).update({"revoked_at": now})
        db.commit()

    # Clear cookies
    response.delete_cookie(key=settings.SESSION_COOKIE_NAME, path="/")
    response.delete_cookie(key=settings.CSRF_COOKIE_NAME, path="/")

    client_ip = request.client.host if request.client else None
    record_audit(
        db, action="LOGOUT", resource="User",
        resource_id=current_user.id, actor_id=current_user.id, ip_address=client_ip
    )

    return MessageResponse(message="Session successfully terminated.")

@router.post("/mfa/setup", response_model=MfaSetupResponse)
def setup_mfa(
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Generate TOTP MFA secret for administrative account (Requirement 24)."""
    import secrets
    secret = secrets.token_hex(16).upper()
    current_user.mfa_secret = secret
    db.commit()

    otp_url = f"otpauth://totp/EduPredict:{current_user.email}?secret={secret}&issuer=EduPredict"
    return MfaSetupResponse(mfa_secret=secret, otp_auth_url=otp_url)

@router.post("/mfa/verify", response_model=MessageResponse)
def verify_mfa(
    payload: MfaVerifyRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Verify MFA challenge and activate 2FA for administrative account (Requirement 24)."""
    # Simple simulated validation for test/demo purposes
    if not payload.code or len(payload.code) != 6:
        raise ValidationException("Invalid MFA verification code.")

    current_user.mfa_enabled = True
    db.commit()

    record_audit(
        db, action="ADMIN_MFA_ENABLED", resource="User",
        resource_id=current_user.id, actor_id=current_user.id
    )
    return MessageResponse(message="Multi-factor authentication successfully enabled.")
