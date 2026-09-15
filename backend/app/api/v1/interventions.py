from typing import Optional, List
from datetime import date, datetime, timezone, timedelta
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.academic import Student, Faculty, StudentFeatures, Enrollment, ClassSection
from app.models.prediction import Prediction, RiskLevel
from app.models.intervention import Intervention, InterventionType, InterventionStatus, InterventionOutcome
from app.schemas.intervention import (
    InterventionCreate, InterventionUpdate, InterventionResponse,
    InterventionOutcomeCreate, InterventionOutcomeResponse
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.core.exceptions import NotFoundException, ForbiddenException, ValidationException
from app.api.deps import get_current_user, require_role, record_audit, authorize_student_access

router = APIRouter(prefix="/interventions", tags=["Interventions"])

@router.get("", response_model=PaginatedResponse[InterventionResponse])
def list_interventions(
    student_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    intervention_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List academic interventions with role-based filtering and privacy safeguards (Requirements 30, 71)."""
    query = db.query(Intervention)

    # Privacy constraint: Students only view their own interventions
    if current_user.role == UserRole.STUDENT:
        if not current_user.student_profile:
            return PaginatedResponse[InterventionResponse](items=[], page=1, page_size=page_size, total=0, total_pages=0)
        query = query.filter(Intervention.student_id == current_user.student_profile.id)
    elif current_user.role == UserRole.FACULTY:
        faculty = current_user.faculty_profile
        if not faculty:
            return PaginatedResponse[InterventionResponse](items=[], page=1, page_size=page_size, total=0, total_pages=0)
        # Filter to interventions where faculty is assigned OR student is enrolled in faculty's class
        query = query.join(Student, Student.id == Intervention.student_id)\
                     .join(Enrollment, Enrollment.student_id == Student.id)\
                     .join(ClassSection, ClassSection.id == Enrollment.class_id)\
                     .filter(ClassSection.faculty_id == faculty.id)\
                     .distinct()
        if student_id:
            authorize_student_access(current_user, student_id, db)
            query = query.filter(Intervention.student_id == student_id)
    elif student_id:
        query = query.filter(Intervention.student_id == student_id)

    if status:
        try:
            query = query.filter(Intervention.status == getattr(InterventionStatus, status.upper()))
        except AttributeError:
            pass

    if intervention_type:
        try:
            query = query.filter(Intervention.intervention_type == getattr(InterventionType, intervention_type.upper()))
        except AttributeError:
            pass

    total = query.count()
    total_pages = (total + page_size - 1) // page_size
    records = query.order_by(desc(Intervention.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for inv in records:
        outcome_resp = None
        if inv.outcome:
            outcome_resp = InterventionOutcomeResponse(
                id=inv.outcome.id,
                pre_score=inv.outcome.pre_score,
                post_score=inv.outcome.post_score,
                pre_attendance=inv.outcome.pre_attendance,
                post_attendance=inv.outcome.post_attendance,
                pre_risk=inv.outcome.pre_risk.value,
                post_risk=inv.outcome.post_risk.value,
                score_improvement=inv.outcome.score_improvement,
                attendance_improvement=inv.outcome.attendance_improvement,
                faculty_assessment=inv.outcome.faculty_assessment if current_user.role != UserRole.STUDENT else "Outcome recorded.",
                outcome_notes=inv.outcome.outcome_notes if current_user.role != UserRole.STUDENT else None,
                recorded_at=inv.outcome.recorded_at
            )

        items.append(InterventionResponse(
            id=inv.id,
            student_id=inv.student.id,
            student_name=f"{inv.student.first_name} {inv.student.last_name}",
            student_roll=inv.student.roll_number,
            assigned_faculty_id=inv.assigned_faculty.id,
            assigned_faculty_name=f"{inv.assigned_faculty.first_name} {inv.assigned_faculty.last_name}",
            intervention_type=inv.intervention_type.value,
            title=inv.title,
            description=inv.description,
            status=inv.status.value,
            start_date=inv.start_date,
            target_date=inv.target_date,
            notes=inv.notes if current_user.role != UserRole.STUDENT else None, # Protect private faculty notes (Requirement 71)
            created_at=inv.created_at,
            outcome=outcome_resp
        ))

    return PaginatedResponse[InterventionResponse](
        items=items,
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages
    )

@router.post("", response_model=InterventionResponse)
def create_intervention(
    payload: InterventionCreate,
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Create a structured academic intervention with baseline snapshot (Requirements 30, 68).
    Enforces that faculty can only assign interventions to students in their permitted scope.
    """
    student = authorize_student_access(current_user, payload.student_id, db)

    # Determine assigned faculty explicitly
    assigned_faculty: Optional[Faculty] = None
    if current_user.role == UserRole.FACULTY and current_user.faculty_profile:
        assigned_faculty = current_user.faculty_profile
    else:
        # For admin, find a faculty member teaching one of the student's classes
        student_enr = db.query(Enrollment).filter(Enrollment.student_id == student.id).first()
        if student_enr and student_enr.class_section:
            assigned_faculty = student_enr.class_section.faculty
        if not assigned_faculty:
            assigned_faculty = db.query(Faculty).first()

    if not assigned_faculty:
        raise ValidationException("No valid faculty assignment could be resolved for this student.")

    try:
        inv_type = getattr(InterventionType, payload.intervention_type.upper())
    except AttributeError:
        raise ValidationException(f"Invalid intervention type: {payload.intervention_type}")

    target_dt = payload.target_date or (date.today() + timedelta(days=30))

    # Snapshot baseline academic state at intervention creation (Requirement 68)
    curr_pred = db.query(Prediction).filter(
        Prediction.student_id == student.id,
        Prediction.is_current == True
    ).first()
    feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == student.id).order_by(desc(StudentFeatures.computed_at)).first()

    now = datetime.now(timezone.utc)
    baseline_pred_id = curr_pred.id if curr_pred else None
    baseline_score = curr_pred.predicted_score if curr_pred else (feat.internal_assessment_score if feat else 65.0)
    baseline_risk = curr_pred.final_risk_level if curr_pred else RiskLevel.MEDIUM
    baseline_att = feat.attendance_percentage if feat else 75.0

    intervention = Intervention(
        student_id=student.id,
        assigned_faculty_id=assigned_faculty.id,
        intervention_type=inv_type,
        title=payload.title,
        description=payload.description,
        status=InterventionStatus.PLANNED,
        start_date=date.today(),
        target_date=target_dt,
        notes=payload.notes,
        baseline_prediction_id=baseline_pred_id,
        baseline_predicted_score=baseline_score,
        baseline_risk_level=baseline_risk,
        baseline_attendance=baseline_att,
        baseline_timestamp=now
    )
    db.add(intervention)
    db.commit()
    db.refresh(intervention)

    record_audit(
        db, action="INTERVENTION_CREATED", resource="Intervention",
        resource_id=intervention.id, actor_id=current_user.id,
        metadata={"student_id": student.id, "type": payload.intervention_type, "title": payload.title}
    )

    return InterventionResponse(
        id=intervention.id,
        student_id=student.id,
        student_name=f"{student.first_name} {student.last_name}",
        student_roll=student.roll_number,
        assigned_faculty_id=assigned_faculty.id,
        assigned_faculty_name=f"{assigned_faculty.first_name} {assigned_faculty.last_name}",
        intervention_type=intervention.intervention_type.value,
        title=intervention.title,
        description=intervention.description,
        status=intervention.status.value,
        start_date=intervention.start_date,
        target_date=intervention.target_date,
        notes=intervention.notes,
        created_at=intervention.created_at,
        outcome=None
    )

@router.put("/{id}", response_model=InterventionResponse)
def update_intervention(
    id: str = Path(...),
    payload: InterventionUpdate = ...,
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """Update intervention status, timeline, or notes with scope verification (Requirement 30)."""
    inv = db.query(Intervention).filter(Intervention.id == id).first()
    if not inv:
        raise NotFoundException("Intervention", id)

    authorize_student_access(current_user, inv.student_id, db)

    if payload.status:
        try:
            inv.status = getattr(InterventionStatus, payload.status.upper())
        except AttributeError:
            raise ValidationException(f"Invalid intervention status: {payload.status}")

    if payload.target_date:
        inv.target_date = payload.target_date

    if payload.notes is not None:
        inv.notes = payload.notes

    db.commit()

    record_audit(
        db, action="INTERVENTION_UPDATED", resource="Intervention",
        resource_id=inv.id, actor_id=current_user.id,
        metadata={"status": inv.status.value}
    )

    outcome_resp = None
    if inv.outcome:
        outcome_resp = InterventionOutcomeResponse(
            id=inv.outcome.id,
            pre_score=inv.outcome.pre_score,
            post_score=inv.outcome.post_score,
            pre_attendance=inv.outcome.pre_attendance,
            post_attendance=inv.outcome.post_attendance,
            pre_risk=inv.outcome.pre_risk.value,
            post_risk=inv.outcome.post_risk.value,
            score_improvement=inv.outcome.score_improvement,
            attendance_improvement=inv.outcome.attendance_improvement,
            faculty_assessment=inv.outcome.faculty_assessment if current_user.role != UserRole.STUDENT else "Outcome recorded.",
            outcome_notes=inv.outcome.outcome_notes if current_user.role != UserRole.STUDENT else None,
            recorded_at=inv.outcome.recorded_at
        )

    return InterventionResponse(
        id=inv.id,
        student_id=inv.student.id,
        student_name=f"{inv.student.first_name} {inv.student.last_name}",
        student_roll=inv.student.roll_number,
        assigned_faculty_id=inv.assigned_faculty.id,
        assigned_faculty_name=f"{inv.assigned_faculty.first_name} {inv.assigned_faculty.last_name}",
        intervention_type=inv.intervention_type.value,
        title=inv.title,
        description=inv.description,
        status=inv.status.value,
        start_date=inv.start_date,
        target_date=inv.target_date,
        notes=inv.notes,
        created_at=inv.created_at,
        outcome=outcome_resp
    )

@router.post("/{id}/outcome", response_model=InterventionOutcomeResponse)
def record_intervention_outcome(
    id: str = Path(...),
    payload: InterventionOutcomeCreate = ...,
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Record post-intervention outcomes evaluated against genuine baseline observations (Requirements 68, 69, 70).
    """
    inv = db.query(Intervention).filter(Intervention.id == id).first()
    if not inv:
        raise NotFoundException("Intervention", id)

    authorize_student_access(current_user, inv.student_id, db)

    try:
        post_r = getattr(RiskLevel, payload.post_risk.upper())
    except AttributeError:
        raise ValidationException(f"Invalid post-intervention risk level: {payload.post_risk}")

    pre_score = inv.baseline_predicted_score if inv.baseline_predicted_score is not None else 65.0
    pre_att = inv.baseline_attendance if inv.baseline_attendance is not None else 75.0
    pre_r = inv.baseline_risk_level or RiskLevel.MEDIUM

    score_gain = round(payload.post_score - pre_score, 1)
    att_gain = round(payload.post_attendance - pre_att, 1)
    
    # Boolean risk reduction evaluation (Requirement 70)
    risk_was_reduced = (post_r == RiskLevel.LOW and pre_r in [RiskLevel.MEDIUM, RiskLevel.HIGH]) or (post_r == RiskLevel.MEDIUM and pre_r == RiskLevel.HIGH)

    outcome = InterventionOutcome(
        intervention_id=inv.id,
        pre_score=pre_score,
        post_score=payload.post_score,
        pre_attendance=pre_att,
        post_attendance=payload.post_attendance,
        pre_risk=pre_r,
        post_risk=post_r,
        score_improvement=score_gain,
        attendance_improvement=att_gain,
        risk_reduced=risk_was_reduced,
        faculty_assessment=payload.faculty_assessment,
        outcome_notes=payload.outcome_notes
    )
    db.add(outcome)

    inv.status = InterventionStatus.COMPLETED
    db.commit()

    record_audit(
        db, action="INTERVENTION_OUTCOME_RECORDED", resource="Intervention",
        resource_id=inv.id, actor_id=current_user.id,
        metadata={"score_improvement": score_gain, "risk_reduced": risk_was_reduced}
    )

    return InterventionOutcomeResponse(
        id=outcome.id,
        pre_score=outcome.pre_score,
        post_score=outcome.post_score,
        pre_attendance=outcome.pre_attendance,
        post_attendance=outcome.post_attendance,
        pre_risk=outcome.pre_risk.value,
        post_risk=outcome.post_risk.value,
        score_improvement=outcome.score_improvement,
        attendance_improvement=outcome.attendance_improvement,
        faculty_assessment=outcome.faculty_assessment,
        outcome_notes=outcome.outcome_notes,
        recorded_at=outcome.recorded_at
    )
