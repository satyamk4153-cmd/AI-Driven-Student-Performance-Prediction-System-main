import os
import sys
import pytest
from fastapi.testclient import TestClient

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from app.main import app

client = TestClient(app)

@pytest.fixture
def faculty_token():
    res = client.post("/api/v1/auth/login", json={"username_or_email": "faculty@edupredict.edu", "password": "FacultyPass123!"})
    return res.json()["access_token"]

@pytest.fixture
def student_token():
    res = client.post("/api/v1/auth/login", json={"username_or_email": "student@edupredict.edu", "password": "StudentPass123!"})
    return res.json()["access_token"]

def test_faculty_list_students(faculty_token):
    headers = {"Authorization": f"Bearer {faculty_token}"}
    response = client.get("/api/v1/students?page=1&page_size=10", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) > 0
    assert data["total"] >= 100

def test_student_get_own_profile(student_token):
    headers = {"Authorization": f"Bearer {student_token}"}
    response = client.get("/api/v1/students/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["roll_number"] in ("CS-2024-001", "CS-2024-042")
    assert "first_name" in data
    assert "predicted_score" in data
    assert "attendance_percentage" in data

def test_student_cannot_list_all_students(student_token):
    headers = {"Authorization": f"Bearer {student_token}"}
    response = client.get("/api/v1/students", headers=headers)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
