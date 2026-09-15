import os
import sys
import pytest
from fastapi.testclient import TestClient

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from app.main import app

client = TestClient(app)

def test_login_student_success():
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "student@edupredict.edu", "password": "StudentPass123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "STUDENT"
    assert data["email"] == "student@edupredict.edu"

def test_login_faculty_success():
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "faculty@edupredict.edu", "password": "FacultyPass123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "FACULTY"

def test_login_admin_success():
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "admin@edupredict.edu", "password": "AdminPass123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "ADMIN"

def test_login_invalid_password():
    response = client.post(
        "/api/v1/auth/login",
        json={"username_or_email": "student@edupredict.edu", "password": "WrongPassword123!"}
    )
    assert response.status_code == 401
    data = response.json()
    assert data["error"]["code"] == "UNAUTHORIZED"

def test_unauthorized_access():
    client.cookies.clear()
    response = client.get("/api/v1/students/me")
    assert response.status_code == 401
