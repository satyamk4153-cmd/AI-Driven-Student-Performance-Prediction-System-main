from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.academic import Student, StudentFeatures
from app.models.prediction import Prediction
from app.schemas.prediction import WhatIfSimulateRequest, WhatIfSimulateResponse, FactorItem, RecommendationItem
from app.api.deps import get_current_user, authorize_student_access
from app.core.exceptions import ForbiddenException
from ml.inference.predictor import predictor

router = APIRouter(prefix="/simulator", tags=["What-If Simulator"])

@router.post("/simulate", response_model=WhatIfSimulateResponse)
def run_simulation(
    payload: WhatIfSimulateRequest,
    student_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Simulate hypothetical adjustments (attendance, study hours, assignments, quiz scores)
    and project expected score shifts, risk migration, and protective factor gains using the actual ML model.
    Enforces strict IDOR protection (Requirement 29).
    """
    # 1. Authorize and resolve target student
    target_student_id: Optional[str] = None

    if current_user.role == UserRole.STUDENT:
        if student_id and current_user.student_profile and current_user.student_profile.id != student_id:
            raise ForbiddenException("Academic privacy restriction: You may only simulate scenarios for your own academic profile.")
        if current_user.student_profile:
            target_student_id = current_user.student_profile.id
    elif student_id:
        # For faculty and admin, enforce scope check
        student = authorize_student_access(current_user, student_id, db)
        target_student_id = student.id

    baseline_features = {}
    baseline_score = 65.0
    baseline_risk = "MEDIUM"

    if target_student_id:
        feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == target_student_id).order_by(desc(StudentFeatures.computed_at)).first()
        pred = db.query(Prediction).filter(Prediction.student_id == target_student_id, Prediction.is_current == True).first()
        if feat:
            baseline_features = {
                "attendance_percentage": feat.attendance_percentage,
                "previous_semester_score": feat.previous_semester_score,
                "previous_gpa": feat.previous_gpa,
                "internal_assessment_score": feat.internal_assessment_score,
                "assignment_average": feat.assignment_average,
                "quiz_average": feat.quiz_average,
                "midterm_score": feat.midterm_score,
                "study_hours_per_week": feat.study_hours_per_week,
                "participation_score": feat.participation_score,
                "completed_assignments_ratio": feat.completed_assignments_ratio,
                "recent_test_average": feat.recent_test_average,
                "backlog_count": feat.backlog_count,
                "subject_count": feat.subject_count,
                "late_submission_ratio": feat.late_submission_ratio,
                "performance_trend": feat.performance_trend,
                "attendance_trend": feat.attendance_trend,
                "recent_decline": feat.recent_decline
            }
        if pred:
            baseline_score = pred.predicted_score
            baseline_risk = pred.final_risk_level.value

    # If no baseline features found, use standard reference vector
    if not baseline_features:
        baseline_features = {
            "attendance_percentage": 70.0,
            "previous_semester_score": 68.0,
            "previous_gpa": 6.8,
            "internal_assessment_score": 65.0,
            "assignment_average": 68.0,
            "quiz_average": 64.0,
            "midterm_score": 65.0,
            "study_hours_per_week": 8.0,
            "participation_score": 65.0,
            "completed_assignments_ratio": 0.75,
            "recent_test_average": 64.0,
            "backlog_count": 0,
            "subject_count": 5,
            "late_submission_ratio": 0.20,
            "performance_trend": -1.0,
            "attendance_trend": -0.5,
            "recent_decline": -5.0
        }
        pred_res_base = predictor.predict(baseline_features)
        baseline_score = pred_res_base["predicted_score"]
        baseline_risk = pred_res_base["final_risk_level"]

    # 2. Inject simulated hypothetical scenario values
    scenario_features = baseline_features.copy()
    att_val = payload.attendance_percentage if payload.attendance_percentage is not None else payload.attendance_rate
    if att_val is not None:
        scenario_features["attendance_percentage"] = att_val
    if payload.study_hours_per_week is not None:
        scenario_features["study_hours_per_week"] = payload.study_hours_per_week
    if payload.completed_assignments_ratio is not None:
        scenario_features["completed_assignments_ratio"] = payload.completed_assignments_ratio
    if payload.quiz_average is not None:
        scenario_features["quiz_average"] = payload.quiz_average
    if payload.internal_assessment_score is not None:
        scenario_features["internal_assessment_score"] = payload.internal_assessment_score
    if payload.recent_test_average is not None:
        scenario_features["recent_test_average"] = payload.recent_test_average
    if payload.previous_semester_score is not None:
        scenario_features["previous_semester_score"] = payload.previous_semester_score

    # Recompute trend adjustments based on hypothetical improvement
    if payload.recent_test_average is not None:
        score_delta = payload.recent_test_average - baseline_features.get("recent_test_average", 65.0)
        if score_delta > 0:
            scenario_features["performance_trend"] = min(5.0, float(baseline_features.get("performance_trend", 0.0) + (score_delta * 0.15)))
            scenario_features["recent_decline"] = max(0.0, float(baseline_features.get("recent_decline", 0.0) + score_delta))

    # 3. Execute inference through ML pipeline
    projected_res = predictor.predict(scenario_features)
    projected_score = projected_res["predicted_score"]
    projected_risk = projected_res["final_risk_level"]
    diff = round(projected_score - baseline_score, 1)

    top_pos = [
        FactorItem(
            feature=f["feature"],
            display_name=f["display_name"],
            value=f["value"],
            impact=f["impact"]
        )
        for f in projected_res["top_positive_factors"]
    ]

    top_neg = [
        FactorItem(
            feature=f["feature"],
            display_name=f["display_name"],
            value=f["value"],
            impact=f["impact"]
        )
        for f in projected_res["top_negative_factors"]
    ]

    recs = [
        RecommendationItem(
            category=r["category"],
            title=r["title"],
            description=r["description"],
            priority=r["priority"],
            target_metric=r.get("target_metric")
        )
        for r in projected_res["recommendations"]
    ]

    # Explicit ethical non-deterministic disclaimer (Requirements 120, 170)
    disclaimer = (
        "Ethical Disclaimer: This simulation is a prospective scenario estimate based on statistical modeling, "
        "not a guaranteed outcome. Real-world academic progress requires sustained effort, attendance, and faculty support."
    )

    return WhatIfSimulateResponse(
        baseline_score=round(baseline_score, 1),
        projected_score=round(projected_score, 1),
        score_difference=diff,
        baseline_risk=baseline_risk,
        projected_risk=projected_risk,
        projected_grade=projected_res["predicted_grade"],
        projected_lower=projected_res["predicted_score_lower"],
        projected_upper=projected_res["predicted_score_upper"],
        disclaimer=disclaimer,
        projected_top_positive=top_pos,
        projected_top_negative=top_neg,
        projected_recommendations=recs
    )
