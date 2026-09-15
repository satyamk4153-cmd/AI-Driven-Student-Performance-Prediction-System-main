import os
import sys
import pytest
from fastapi.testclient import TestClient

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from app.main import app
from app.database import SessionLocal
from app.models.user import User, UserRole
from app.models.academic import Student, Faculty, Enrollment, ClassSection

client = TestClient(app)

def get_auth_token(username: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"username_or_email": username, "password": password})
    assert res.status_code == 200, f"Login failed for {username}: {res.text}"
    return res.json()["access_token"]

def test_student_idor_cross_student_access_denied():
    """
    IDOR Prevention (Requirements 25, 27):
    A logged-in student must NOT be permitted to access another student's profile, predictions, or history.
    """
    token_student = get_auth_token("student@edupredict.edu", "StudentPass123!")
    headers = {"Authorization": f"Bearer {token_student}"}

    db = SessionLocal()
    try:
        # Find current student
        student_user = db.query(User).filter(User.email == "student@edupredict.edu").first()
        my_student_id = student_user.student_profile.id

        # Find another student
        other_student = db.query(Student).filter(Student.id != my_student_id).first()
        assert other_student is not None, "Need at least two students in seeded DB"
        other_id = other_student.id
    finally:
        db.close()

    # 1. Accessing own profile should succeed
    my_res = client.get(f"/api/v1/students/{my_student_id}", headers=headers)
    assert my_res.status_code == 200

    # 2. Accessing other student's profile must return 403 Forbidden
    other_res = client.get(f"/api/v1/students/{other_id}", headers=headers)
    assert other_res.status_code == 403

    # 3. Accessing other student's predictions must return 403 Forbidden
    pred_res = client.get(f"/api/v1/predictions/{other_id}", headers=headers)
    assert pred_res.status_code == 403

    # 4. Accessing other student's prediction history must return 403 Forbidden
    hist_res = client.get(f"/api/v1/predictions/{other_id}/history", headers=headers)
    assert hist_res.status_code == 403

    # 5. Simulating for another student must return 403 Forbidden
    sim_payload = {"study_hours_per_week": 20, "attendance_rate": 90}
    sim_res = client.post(f"/api/v1/simulator/simulate?student_id={other_id}", headers=headers, json=sim_payload)
    assert sim_res.status_code == 403

def test_faculty_caseload_scoping_and_cross_access_denied():
    """
    Faculty Scope Enforcement (Requirements 26, 28):
    Faculty may only view or simulate students enrolled in courses they teach.
    """
    token_faculty = get_auth_token("faculty@edupredict.edu", "FacultyPass123!")
    headers = {"Authorization": f"Bearer {token_faculty}"}

    db = SessionLocal()
    try:
        faculty_user = db.query(User).filter(User.email == "faculty@edupredict.edu").first()
        faculty_id = faculty_user.faculty_profile.id

        # Enrolled student in faculty's class
        assigned_student = db.query(Student).join(Enrollment).join(ClassSection).filter(
            ClassSection.faculty_id == faculty_id
        ).first()

        # Unassigned student NOT enrolled in any class of this faculty
        assigned_student_ids = [s.id for s in db.query(Student.id).join(Enrollment).join(ClassSection).filter(
            ClassSection.faculty_id == faculty_id
        ).all()]

        unassigned_student = db.query(Student).filter(~Student.id.in_(assigned_student_ids)).first()
    finally:
        db.close()

    assert assigned_student is not None, "Faculty must have at least one enrolled student"

    # 1. Faculty accessing assigned student succeeds
    assigned_res = client.get(f"/api/v1/students/{assigned_student.id}", headers=headers)
    assert assigned_res.status_code == 200

    # 2. Faculty simulating assigned student succeeds
    sim_payload = {"study_hours_per_week": 15, "attendance_rate": 85}
    sim_assigned = client.post(f"/api/v1/simulator/simulate?student_id={assigned_student.id}", headers=headers, json=sim_payload)
    assert sim_assigned.status_code == 200

    # 3. Faculty accessing unassigned student must return 403 Forbidden
    if unassigned_student:
        unassigned_res = client.get(f"/api/v1/students/{unassigned_student.id}", headers=headers)
        assert unassigned_res.status_code == 403

        sim_unassigned = client.post(f"/api/v1/simulator/simulate?student_id={unassigned_student.id}", headers=headers, json=sim_payload)
        assert sim_unassigned.status_code == 403

def test_admin_full_institutional_access():
    """
    Administrative Role Matrix (Requirement 29):
    Admin role possesses institution-wide read access to student records and models.
    """
    token_admin = get_auth_token("admin@edupredict.edu", "AdminPass123!")
    headers = {"Authorization": f"Bearer {token_admin}"}

    db = SessionLocal()
    try:
        any_student = db.query(Student).first()
    finally:
        db.close()

    assert any_student is not None
    res = client.get(f"/api/v1/students/{any_student.id}", headers=headers)
    assert res.status_code == 200

    models_res = client.get("/api/v1/models", headers=headers)
    assert models_res.status_code == 200
