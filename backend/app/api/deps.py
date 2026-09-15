from datetime import datetime, timezone
from typing import Optional, List
from fastapi import Depends, Request, Header, Cookie
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.config import settings
from app.core.security import hash_token, check_rate_limit
from app.core.exceptions import UnauthorizedException, ForbiddenException, NotFoundException, AppException
from app.models.user import User, UserRole, UserSession
from app.models.academic import Student, Faculty, ClassSection, Enrollment
from app.models.audit import AuditLog

def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
    edupredict_session: Optional[str] = Cookie(None),
    authorization: Optional[str] = Header(None)
) -> User:
    """
    Extract and authenticate user via secure HttpOnly session cookie (Requirement 15).
    Falls back to Bearer header for automated integration test clients.
    """
    raw_token = None
    is_cookie_session = False

    if authorization and authorization.startswith("Bearer "):
        raw_token = authorization.split(" ")[1].strip()
        is_cookie_session = False
    elif edupredict_session:
        raw_token = edupredict_session
        is_cookie_session = True

    if not raw_token:
        raise UnauthorizedException("Authentication session required.")

    # CSRF Double-Submit Validation for cookie-based mutating requests (Requirements 18, 79)
    if is_cookie_session and request.method in ("POST", "PUT", "DELETE", "PATCH"):
        if not request.url.path.endswith(("/auth/login", "/auth/forgot-password", "/auth/reset-password", "/auth/logout")):
            csrf_header = request.headers.get("x-csrf-token")
            csrf_cookie = request.cookies.get(settings.CSRF_COOKIE_NAME)
            if not csrf_header or not csrf_cookie or csrf_header != csrf_cookie:
                raise ForbiddenException("Cross-Site Request Forgery (CSRF) verification failed.")

    token_h = hash_token(raw_token)
    now = datetime.now(timezone.utc)

    session = db.query(UserSession).filter(
        UserSession.session_token_hash == token_h
    ).first()

    if not session or session.revoked_at is not None:
        raise UnauthorizedException("Invalid, expired, or revoked session. Please log in again.")

    expires_at = session.expires_at
    if expires_at and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        raise UnauthorizedException("Invalid, expired, or revoked session. Please log in again.")

    user = session.user
    if not user:
        raise UnauthorizedException("User associated with this session no longer exists.")

    if not user.is_active:
        raise ForbiddenException("Account has been deactivated. Please contact administration.")

    # Update session activity
    session.last_seen_at = now
    db.commit()

    return user

def require_role(allowed_roles: List[UserRole]):
    """RBAC dependency checking that current user possesses an authorized role."""
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenException(
                f"Role '{current_user.role.value}' is not authorized to access this academic resource."
            )
        return current_user
    return role_checker

def authorize_student_access(
    current_user: User,
    student_id: str,
    db: Session
) -> Student:
    """
    Centralized Student Scope Authorization Guard (Requirements 25, 26, 27, 28, 29, 30).
    Enforces strict institutional boundary rules across all student-related endpoints:
      - ADMIN: Granted institutional access.
      - FACULTY: Allowed only if student is enrolled in a class taught by the faculty member.
      - STUDENT: Allowed only for the student's own verified student profile.
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("Student", student_id)

    if current_user.role == UserRole.ADMIN:
        return student

    if current_user.role == UserRole.STUDENT:
        if not current_user.student_profile or current_user.student_profile.id != student_id:
            raise ForbiddenException(
                "Academic privacy restriction: You may only access your own academic records."
            )
        return student

    if current_user.role == UserRole.FACULTY:
        faculty = current_user.faculty_profile
        if not faculty:
            raise ForbiddenException("Faculty profile not associated with authenticated account.")

        # Check if student is enrolled in any class section taught by this faculty member
        is_assigned = db.query(Enrollment).join(ClassSection).filter(
            ClassSection.faculty_id == faculty.id,
            Enrollment.student_id == student.id
        ).first() is not None

        if not is_assigned:
            raise ForbiddenException(
                "Scope restriction: You are not authorized to access students outside your assigned classes or caseload."
            )
        return student

    raise ForbiddenException("Unauthorized access attempt.")

def record_audit(
    db: Session,
    action: str,
    resource: str,
    resource_id: Optional[str] = None,
    actor_id: Optional[str] = None,
    metadata: Optional[dict] = None,
    ip_address: Optional[str] = None
):
    """
    Utility to record tamper-evident append-only audit events with SHA-256 hash chaining (Requirements 32, 33).
    """
    try:
        # Fetch previous record to maintain hash chain
        last_log = db.query(AuditLog).order_by(AuditLog.created_at.desc()).first()
        prev_hash = last_log.current_record_hash if last_log and last_log.current_record_hash else "GENESIS_HASH_EDUPREDICT_2026"

        now = datetime.now(timezone.utc)
        curr_hash = AuditLog.compute_record_hash(
            prev_hash=prev_hash,
            actor_id=actor_id or "SYSTEM",
            action=action,
            resource=resource,
            resource_id=resource_id or "",
            timestamp_iso=now.isoformat(),
            metadata=metadata or {}
        )

        log_entry = AuditLog(
            actor_user_id=actor_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            ip_address=ip_address,
            metadata_json=metadata,
            timestamp=now,
            previous_record_hash=prev_hash,
            current_record_hash=curr_hash
        )
        db.add(log_entry)
        db.commit()
    except Exception as e:
        db.rollback()
        # Audit logging failure is written to stderr/logger, never exposed to user
        print(f"[AUDIT ERROR] Failed to record audit log: {e}")
