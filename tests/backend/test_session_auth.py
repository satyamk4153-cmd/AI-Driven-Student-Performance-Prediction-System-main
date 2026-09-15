import os
import sys
import pytest
from fastapi.testclient import TestClient

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from app.main import app
from app.database import SessionLocal
from app.models.user import UserSession, PasswordResetToken, User
from app.core.security import hash_token

client = TestClient(app)

def test_auth_config_endpoint():
    """Verify /auth/config exposes environment and demo mode status (Requirement 80)."""
    response = client.get("/api/v1/auth/config")
    assert response.status_code == 200
    data = response.json()
    assert "demo_mode" in data
    assert "app_env" in data
    assert "edupredict_csrf" in response.cookies

def test_session_cookie_login_and_database_persistence():
    """Verify login sets HttpOnly session cookie and stores SHA-256 hashed record in user_sessions (Requirement 15)."""
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "faculty@edupredict.edu", "password": "FacultyPass123!"}
    )
    assert response.status_code == 200
    assert "edupredict_session" in response.cookies
    raw_token = response.cookies["edupredict_session"]
    token_h = hash_token(raw_token)

    db = SessionLocal()
    try:
        session_rec = db.query(UserSession).filter(UserSession.session_token_hash == token_h).first()
        assert session_rec is not None
        assert session_rec.revoked_at is None
        assert session_rec.user.email == "faculty@edupredict.edu"
    finally:
        db.close()

def test_logout_session_revocation():
    """Verify logout revokes session server-side and subsequent requests with old cookie fail (Requirement 15, 16)."""
    # 1. Log in
    login_res = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "student@edupredict.edu", "password": "StudentPass123!"}
    )
    assert login_res.status_code == 200
    raw_token = login_res.cookies["edupredict_session"]
    token_h = hash_token(raw_token)

    # 2. Access authenticated resource using cookie set on client instance
    auth_client = TestClient(app)
    auth_client.cookies.set("edupredict_session", raw_token)

    me_res = auth_client.get("/api/v1/auth/me")
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "student@edupredict.edu"

    # 3. Log out
    logout_res = auth_client.post("/api/v1/auth/logout")
    assert logout_res.status_code == 200

    # 4. Verify in DB that session was revoked
    db = SessionLocal()
    try:
        session_rec = db.query(UserSession).filter(UserSession.session_token_hash == token_h).first()
        assert session_rec is not None
        assert session_rec.revoked_at is not None
    finally:
        db.close()

    # 5. Subsequent request with old cookie must fail
    old_cookie_client = TestClient(app)
    old_cookie_client.cookies.set("edupredict_session", raw_token)
    old_cookie_res = old_cookie_client.get("/api/v1/auth/me")
    assert old_cookie_res.status_code == 401

def test_forgot_and_reset_password_lifecycle():
    """Verify forgot-password token creation, password reset, and single-use constraint (Requirement 16, 23)."""
    # Request reset
    forgot_res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "student@edupredict.edu"}
    )
    assert forgot_res.status_code == 200
    data = forgot_res.json()
    reset_token = data.get("reset_token")
    assert reset_token is not None # in DEMO_MODE, token is returned for testing

    token_h = hash_token(reset_token)

    # Complete reset
    new_pass = "StudentPass2026_Updated!"
    reset_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": new_pass}
    )
    assert reset_res.status_code == 200

    # Verify token is now consumed (single-use)
    second_reset_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": "AnotherPassword123!"}
    )
    assert second_reset_res.status_code == 422 or second_reset_res.status_code == 400

    # Log in with new credentials
    login_new = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "student@edupredict.edu", "password": new_pass}
    )
    assert login_new.status_code == 200

    # Restore original password for other tests
    client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {login_new.json()['access_token']}"},
        json={"current_password": new_pass, "new_password": "StudentPass123!"}
    )
