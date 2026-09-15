import os
import sys
import pytest
from fastapi.testclient import TestClient

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from app.main import app
from ml.inference.predictor import predictor

client = TestClient(app)

def test_dynamic_confidence_score():
    """Verify that predictor computes calibrated confidence score rather than static."""
    sample_features = {
        "attendance_percentage": 65.0,
        "previous_semester_score": 60.0,
        "previous_gpa": 6.2,
        "internal_assessment_score": 58.0,
        "assignment_average": 62.0,
        "quiz_average": 55.0,
        "midterm_score": 58.0,
        "study_hours_per_week": 6.0,
        "participation_score": 50.0,
        "completed_assignments_ratio": 0.65,
        "recent_test_average": 52.0,
        "backlog_count": 2,
        "subject_count": 5,
        "late_submission_ratio": 0.35,
        "performance_trend": -2.1,
        "attendance_trend": -1.2,
        "recent_decline": -8.0
    }
    res = predictor.predict(sample_features)
    assert "confidence_score" in res
    assert 0.70 <= res["confidence_score"] <= 1.0
    assert res["final_risk_level"] in ["MEDIUM", "HIGH"]

def test_students_risk_filtering():
    """Verify faculty can filter student list by HIGH risk level."""
    # 1. Login as faculty
    login_res = client.post("/api/v1/auth/login", json={
        "username_or_email": "faculty@edupredict.edu",
        "password": "FacultyPass123!"
    })
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Query students with risk_level=HIGH
    resp = client.get("/api/v1/students?risk_level=HIGH", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    # All items returned should have risk_level == HIGH
    for student in data["items"]:
        assert student["risk_level"] == "HIGH"

def test_intervention_creation_without_target_date():
    """Verify creating intervention without explicit target_date succeeds with 30-day default."""
    login_res = client.post("/api/v1/auth/login", json={
        "username_or_email": "faculty@edupredict.edu",
        "password": "FacultyPass123!"
    })
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get a student ID
    st_res = client.get("/api/v1/students?page=1&page_size=1", headers=headers)
    student_id = st_res.json()["items"][0]["id"]

    # Create intervention with target_date = None
    create_res = client.post("/api/v1/interventions", headers=headers, json={
        "student_id": student_id,
        "intervention_type": "STUDY_PLANNING",
        "title": "Automated Test Workshop",
        "description": "Verifying target_date defaulting behavior",
        "target_date": None,
        "notes": "Test notes"
    })
    assert create_res.status_code == 200
    created = create_res.json()
    assert created["title"] == "Automated Test Workshop"
    assert created["target_date"] is not None
