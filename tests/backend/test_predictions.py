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
def student_token():
    res = client.post("/api/v1/auth/login", json={"username_or_email": "student@edupredict.edu", "password": "StudentPass123!"})
    return res.json()["access_token"]

def test_what_if_simulator(student_token):
    headers = {"Authorization": f"Bearer {student_token}"}
    payload = {
        "attendance_percentage": 85.0,
        "study_hours_per_week": 16.0,
        "completed_assignments_ratio": 0.95,
        "quiz_average": 78.0,
        "internal_assessment_score": 80.0,
        "recent_test_average": 82.0
    }
    response = client.post("/api/v1/simulator/simulate", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "baseline_score" in data
    assert "projected_score" in data
    assert "projected_risk" in data
    assert "disclaimer" in data
    assert "projected_top_positive" in data
    assert data["projected_score"] >= data["baseline_score"] # Improvements lead to higher projected score
