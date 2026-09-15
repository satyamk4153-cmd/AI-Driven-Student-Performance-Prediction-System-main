from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
import numpy as np

from app.database import get_db
from app.models.user import User, UserRole
from app.models.academic import Student, Department, Course, ClassSection, StudentFeatures, AssessmentRecord, Enrollment
from app.models.prediction import Prediction, RiskLevel
from app.models.intervention import Intervention, InterventionOutcome, InterventionStatus
from app.schemas.admin import InstitutionalMetricsResponse
from app.api.deps import require_role

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/institutional", response_model=InstitutionalMetricsResponse)
def get_institutional_metrics(
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Retrieve institution-level intelligence based on real database records with zero fabricated fallback metrics (Requirements 1, 75, 76).
    """
    total_students = db.query(Student).count()
    total_faculty = db.query(User).filter(User.role == UserRole.FACULTY).count()
    total_courses = db.query(Course).count()

    preds = db.query(Prediction).filter(Prediction.is_current == True).all()

    high_risk = sum(1 for p in preds if p.final_risk_level == RiskLevel.HIGH)
    med_risk = sum(1 for p in preds if p.final_risk_level == RiskLevel.MEDIUM)
    low_risk = sum(1 for p in preds if p.final_risk_level == RiskLevel.LOW)
    
    # Return None instead of fake 70.0 if no predictions exist
    avg_pred = round(float(np.mean([p.predicted_score for p in preds])), 1) if preds else None

    active_inv = db.query(Intervention).filter(
        Intervention.status.in_([InterventionStatus.PLANNED, InterventionStatus.IN_PROGRESS])
    ).count()

    completed_inv = db.query(InterventionOutcome).all()
    # Return None instead of fake 12.5 if no completed outcomes exist
    avg_gain = round(float(np.mean([o.score_improvement for o in completed_inv])), 1) if completed_inv else None

    # Department breakdown
    depts = db.query(Department).all()
    dept_summary = []
    for d in depts:
        dept_student_count = db.query(Student).join(Student.program).filter(Student.program.has(department_id=d.id)).count()
        dept_summary.append({
            "department_code": d.code,
            "department_name": d.name,
            "enrolled_students": dept_student_count
        })

    total_preds = len(preds)
    if total_preds > 0:
        risk_pct = {
            "HIGH": round((high_risk / total_preds) * 100, 1),
            "MEDIUM": round((med_risk / total_preds) * 100, 1),
            "LOW": round((low_risk / total_preds) * 100, 1)
        }
    else:
        risk_pct = {"HIGH": 0.0, "MEDIUM": 0.0, "LOW": 0.0}

    return InstitutionalMetricsResponse(
        total_students=total_students,
        total_faculty=total_faculty,
        total_courses=total_courses,
        average_predicted_score=avg_pred,
        high_risk_count=high_risk,
        medium_risk_count=med_risk,
        low_risk_count=low_risk,
        active_interventions_count=active_inv,
        completed_interventions_count=len(completed_inv),
        average_intervention_score_gain=avg_gain,
        risk_distribution_percentage=risk_pct,
        department_summary=dept_summary
    )

@router.get("/attendance-vs-score")
def get_attendance_vs_score(
    limit: int = Query(60, ge=10, le=200),
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Retrieve paired attendance percentage and predicted final score data points for scatter chart."""
    preds = db.query(Prediction).filter(Prediction.is_current == True).limit(limit).all()
    points = []
    for p in preds:
        feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == p.student_id).first()
        if feat:
            points.append({
                "student_id": p.student_id,
                "roll_number": p.student.roll_number,
                "student_name": f"{p.student.first_name} {p.student.last_name}",
                "attendance": feat.attendance_percentage,
                "predicted_score": p.predicted_score,
                "risk_level": p.final_risk_level.value
            })
    return points

@router.get("/prediction-vs-actual")
def get_prediction_vs_actual_analysis(
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Evaluate prediction error metrics against genuine finalized course outcomes (Requirement 67).
    Guarantees that predictions are only compared with finalized actual outcomes recorded AFTER
    the prediction timestamp (prediction_timestamp < actual_timestamp).
    If no finalized comparison records exist, returns sample_size=0 and null metrics with zero fabricated numbers.
    """
    # Join predictions with enrollments having finalized grades/scores
    enrollments_with_actuals = db.query(Enrollment, Prediction).join(
        Prediction,
        (Prediction.student_id == Enrollment.student_id) &
        (Prediction.is_current == True)
    ).filter(
        Enrollment.final_score.isnot(None),
        Enrollment.finalized_at.isnot(None)
    ).all()

    comparison_points = []
    errors = []

    for enr, pred in enrollments_with_actuals:
        # Strictly enforce temporal causality: prediction must precede finalized actual outcome
        pred_created = pred.created_at
        enr_finalized = enr.finalized_at
        if pred_created and pred_created.tzinfo is None:
            pred_created = pred_created.replace(tzinfo=timezone.utc)
        if enr_finalized and enr_finalized.tzinfo is None:
            enr_finalized = enr_finalized.replace(tzinfo=timezone.utc)

        if pred_created < enr_finalized:
            actual = float(enr.final_score)
            p_score = float(pred.predicted_score)
            err = round(p_score - actual, 2)
            abs_err = round(abs(err), 2)
            errors.append(abs_err)
            comparison_points.append({
                "roll_number": pred.student.roll_number,
                "course_code": enr.class_section.course.code if enr.class_section else "",
                "actual_score": actual,
                "predicted_score": p_score,
                "error": err,
                "absolute_error": abs_err,
                "prediction_timestamp": pred.created_at.isoformat(),
                "finalized_timestamp": enr.finalized_at.isoformat(),
                "target_source": "enrollment.final_score"
            })

    if not errors:
        return {
            "mean_absolute_error": None,
            "root_mean_squared_error": None,
            "sample_size": 0,
            "typical_error_points": "No validated post-prediction finalized outcomes available.",
            "comparison_data": []
        }

    mae = round(float(np.mean(errors)), 2)
    rmse = round(float(np.sqrt(np.mean(np.square(errors)))), 2)

    return {
        "mean_absolute_error": mae,
        "root_mean_squared_error": rmse,
        "sample_size": len(comparison_points),
        "typical_error_points": f"Approximately ±{mae} points",
        "comparison_data": comparison_points[:50]
    }
