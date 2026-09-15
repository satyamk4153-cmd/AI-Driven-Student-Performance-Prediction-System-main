from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, case

from app.database import get_db
from app.core.config import settings
from app.models.user import User, UserRole
from app.models.academic import Faculty, ClassSection, Student, StudentFeatures, AssessmentRecord, AttendanceRecord, Enrollment
from app.models.prediction import Prediction, RiskLevel
from app.models.intervention import Intervention, InterventionStatus
from app.schemas.common import PaginatedResponse
from app.api.deps import require_role

router = APIRouter(prefix="/faculty", tags=["Faculty"])

@router.get("/classes")
def get_faculty_classes(
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Retrieve assigned course classes and enrolled student stats for the faculty member."""
    faculty = current_user.faculty_profile
    if not faculty and current_user.role == UserRole.FACULTY:
        return []

    query = db.query(ClassSection)
    if faculty and current_user.role == UserRole.FACULTY:
        query = query.filter(ClassSection.faculty_id == faculty.id)

    classes = query.all()
    results = []
    for c in classes:
        enrollments = c.enrollments
        student_ids = [e.student_id for e in enrollments]
        
        preds = db.query(Prediction).filter(
            Prediction.student_id.in_(student_ids),
            Prediction.is_current == True
        ).all() if student_ids else []

        high_risk = sum(1 for p in preds if p.final_risk_level == RiskLevel.HIGH)
        med_risk = sum(1 for p in preds if p.final_risk_level == RiskLevel.MEDIUM)
        low_risk = sum(1 for p in preds if p.final_risk_level == RiskLevel.LOW)
        avg_pred = round(sum(p.predicted_score for p in preds) / len(preds), 1) if preds else 0.0

        results.append({
            "class_id": c.id,
            "course_code": c.course.code,
            "course_name": c.course.name,
            "term_name": c.term.name,
            "section_name": c.section_name,
            "enrolled_count": len(enrollments),
            "average_predicted_score": avg_pred,
            "high_risk_count": high_risk,
            "medium_risk_count": med_risk,
            "low_risk_count": low_risk
        })

    return results

@router.get("/at-risk")
def get_at_risk_students(
    class_id: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    trend: Optional[str] = Query(None), # "declining", "stable", "improving"
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Dedicated endpoint powering /faculty/at-risk (Requirements 73, 75).
    Scopes students strictly to the faculty member's caseload, filters and sorts in the database,
    and applies SQL-level pagination before fetching.
    """
    query = db.query(Prediction).join(Student, Student.id == Prediction.student_id)\
                               .filter(Prediction.is_current == True)

    # Faculty Scope (Requirement 75): only authorized students enrolled in faculty's classes
    if current_user.role == UserRole.FACULTY:
        faculty = current_user.faculty_profile
        if not faculty:
            return {"items": [], "page": page, "page_size": page_size, "total": 0, "total_pages": 0}

        query = query.join(Enrollment, Enrollment.student_id == Student.id)\
                     .join(ClassSection, ClassSection.id == Enrollment.class_id)\
                     .filter(ClassSection.faculty_id == faculty.id)

    # Class filter
    if class_id:
        if current_user.role != UserRole.FACULTY:
            query = query.join(Enrollment, Enrollment.student_id == Student.id)
        query = query.filter(Enrollment.class_id == class_id)

    # Risk filter
    if risk_level:
        try:
            r_enum = RiskLevel(risk_level.upper())
            query = query.filter(Prediction.final_risk_level == r_enum)
        except (ValueError, KeyError):
            pass
    else:
        query = query.filter(Prediction.final_risk_level.in_([RiskLevel.HIGH, RiskLevel.MEDIUM]))

    # Trend filter
    if trend in ["declining", "improving", "stable"]:
        query = query.join(StudentFeatures, StudentFeatures.student_id == Student.id)
        if trend == "declining":
            query = query.filter(StudentFeatures.performance_trend < -0.5)
        elif trend == "improving":
            query = query.filter(StudentFeatures.performance_trend > 0.5)
        elif trend == "stable":
            query = query.filter(StudentFeatures.performance_trend >= -0.5, StudentFeatures.performance_trend <= 0.5)

    query = query.distinct()

    # Explicit SQL Risk ordering: HIGH (1) -> MEDIUM (2) -> LOW (3), then lowest predicted_score first (Requirement 73)
    risk_order = case(
        (Prediction.final_risk_level == RiskLevel.HIGH, 1),
        (Prediction.final_risk_level == RiskLevel.MEDIUM, 2),
        (Prediction.final_risk_level == RiskLevel.LOW, 3),
        else_=4
    )
    query = query.order_by(risk_order.asc(), Prediction.predicted_score.asc())

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    preds = query.offset((page - 1) * page_size).limit(page_size).all()

    att_thresh = settings.DEFAULT_ATTENDANCE_THRESHOLD # 75.0

    results = []
    for p in preds:
        s = p.student
        feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == s.id).order_by(desc(StudentFeatures.computed_at)).first()
        last_ass = db.query(AssessmentRecord).filter(
            AssessmentRecord.student_id == s.id
        ).order_by(desc(AssessmentRecord.sequence_number)).first()

        concerns = []
        if feat:
            if feat.attendance_percentage < att_thresh:
                concerns.append(f"Low Attendance ({feat.attendance_percentage:.0f}%)")
            if feat.recent_decline < -6.0:
                concerns.append(f"Recent Decline ({feat.recent_decline:.1f} pts)")
            if feat.backlog_count > 0:
                concerns.append(f"{feat.backlog_count} Backlog(s)")
            if feat.completed_assignments_ratio < 0.75:
                concerns.append("Incomplete Assignments")
        if not concerns:
            concerns.append("Marginal Predicted Score")

        active_interventions = db.query(Intervention).filter(
            Intervention.student_id == s.id,
            Intervention.status.in_([InterventionStatus.PLANNED, InterventionStatus.IN_PROGRESS])
        ).count()

        results.append({
            "student_id": s.id,
            "student_name": f"{s.first_name} {s.last_name}",
            "roll_number": s.roll_number,
            "program_code": s.program.code if s.program else "",
            "predicted_score": p.predicted_score,
            "predicted_grade": p.predicted_grade,
            "risk_level": p.final_risk_level.value,
            "performance_trend": feat.performance_trend if feat else 0.0,
            "attendance_percentage": feat.attendance_percentage if feat else 0.0,
            "last_assessment": {
                "title": last_ass.title if last_ass else "N/A",
                "score": last_ass.obtained_score if last_ass else 0.0
            },
            "primary_concerns": concerns,
            "active_interventions_count": active_interventions
        })

    return {
        "items": results,
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages
    }
