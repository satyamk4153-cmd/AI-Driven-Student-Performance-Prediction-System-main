from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Path
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, asc

from app.database import get_db
from app.core.exceptions import NotFoundException, ForbiddenException
from app.models.user import User, UserRole
from app.models.academic import Student, Program, Department, AssessmentRecord, AttendanceRecord, StudentFeatures, Enrollment, ClassSection, Course
from app.models.prediction import Prediction, PredictionExplanation, RiskLevel
from app.models.intervention import Intervention, InterventionStatus
from app.schemas.student import StudentSummary, StudentDetail, AssessmentItem, AttendanceDayItem, SubjectPerformanceItem
from app.schemas.common import PaginatedResponse
from app.api.deps import get_current_user, require_role, authorize_student_access

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("", response_model=PaginatedResponse[StudentSummary])
def list_students(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    program_id: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("predicted_score"),
    sort_desc: bool = Query(False),
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    List students with server-side filtering, sorting before pagination, and strict faculty scope enforcement (Requirements 25, 73, 74).
    """
    query = db.query(Student).join(Student.program)

    # Faculty Scope Constraint (Requirement 25, 26): Faculty can only list students in their assigned classes
    if current_user.role == UserRole.FACULTY:
        faculty = current_user.faculty_profile
        if not faculty:
            return PaginatedResponse[StudentSummary](items=[], page=page, page_size=page_size, total=0, total_pages=0)
        query = query.join(Enrollment, Enrollment.student_id == Student.id)\
                     .join(ClassSection, ClassSection.id == Enrollment.class_id)\
                     .filter(ClassSection.faculty_id == faculty.id)\
                     .distinct()

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Student.first_name.ilike(term),
                Student.last_name.ilike(term),
                Student.roll_number.ilike(term)
            )
        )

    if program_id:
        query = query.filter(Student.program_id == program_id)

    # Risk level filtering in SQL (Requirement 73)
    prediction_joined = False
    if risk_level:
        try:
            r_enum = RiskLevel(risk_level.upper())
            query = query.join(
                Prediction,
                (Prediction.student_id == Student.id) & (Prediction.is_current == True)
            ).filter(Prediction.final_risk_level == r_enum)
            prediction_joined = True
        except (ValueError, KeyError):
            pass

    # Server-side sorting before pagination (Requirement 74)
    # Outer join current predictions / features for SQL-level sorting
    if sort_by == "predicted_score":
        if not prediction_joined:
            query = query.outerjoin(Prediction, (Prediction.student_id == Student.id) & (Prediction.is_current == True))
        order_clause = desc(Prediction.predicted_score) if sort_desc else asc(Prediction.predicted_score)
        query = query.order_by(order_clause, Student.roll_number.asc())
    elif sort_by == "attendance":
        query = query.outerjoin(StudentFeatures, StudentFeatures.student_id == Student.id)
        order_clause = desc(StudentFeatures.attendance_percentage) if sort_desc else asc(StudentFeatures.attendance_percentage)
        query = query.order_by(order_clause, Student.roll_number.asc())
    else:
        query = query.order_by(Student.roll_number.asc())

    total = query.count()
    total_pages = (total + page_size - 1) // page_size

    students = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for s in students:
        feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == s.id).order_by(desc(StudentFeatures.computed_at)).first()
        pred = db.query(Prediction).filter(Prediction.student_id == s.id, Prediction.is_current == True).first()
        interventions_count = db.query(Intervention).filter(
            Intervention.student_id == s.id,
            Intervention.status.in_([InterventionStatus.PLANNED, InterventionStatus.IN_PROGRESS])
        ).count()

        items.append(StudentSummary(
            id=s.id,
            roll_number=s.roll_number,
            first_name=s.first_name,
            last_name=s.last_name,
            full_name=f"{s.first_name} {s.last_name}",
            program_code=s.program.code,
            program_name=s.program.name,
            current_semester=s.current_semester,
            status=s.status.value,
            attendance_percentage=feat.attendance_percentage if feat else None,
            predicted_score=pred.predicted_score if pred else None,
            predicted_grade=pred.predicted_grade if pred else None,
            risk_level=pred.final_risk_level.value if pred else "LOW",
            performance_trend=feat.performance_trend if feat else 0.0,
            recent_decline=feat.recent_decline if feat else 0.0,
            active_interventions_count=interventions_count
        ))

    return PaginatedResponse[StudentSummary](
        items=items,
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages
    )

@router.get("/me", response_model=StudentDetail)
def get_my_student_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve personal academic profile for the authenticated student user."""
    if current_user.role != UserRole.STUDENT or not current_user.student_profile:
        raise ForbiddenException("Only registered students can access their personal academic dashboard.")
    return _build_student_detail(current_user.student_profile.id, db)

@router.get("/{id}", response_model=StudentDetail)
def get_student_detail(
    id: str = Path(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve comprehensive student profile, features, prediction, and timeline.
    Guarded by centralized authorize_student_access to eliminate IDOR (Requirement 27).
    """
    student = authorize_student_access(current_user, id, db)
    return _build_student_detail(student.id, db)

def _build_student_detail(student_id: str, db: Session) -> StudentDetail:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("Student", student_id)

    feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == student.id).order_by(desc(StudentFeatures.computed_at)).first()
    pred = db.query(Prediction).filter(Prediction.student_id == student.id, Prediction.is_current == True).first()

    # Assessments
    assessments_db = db.query(AssessmentRecord).filter(
        AssessmentRecord.student_id == student.id
    ).order_by(AssessmentRecord.sequence_number).all()

    assessment_items = [
        AssessmentItem(
            id=a.id,
            title=a.title,
            assessment_type=a.assessment_type.value,
            sequence_number=a.sequence_number,
            max_score=a.max_score,
            obtained_score=a.obtained_score,
            submission_date=a.submission_date,
            is_late=a.is_late
        )
        for a in assessments_db
    ]

    # Attendance logs (recent 30 days)
    attendance_db = db.query(AttendanceRecord).filter(
        AttendanceRecord.student_id == student.id
    ).order_by(desc(AttendanceRecord.date)).limit(30).all()

    attendance_items = [
        AttendanceDayItem(date=att.date, status=att.status.value)
        for att in attendance_db
    ]

    # Subject performances
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == student.id).all()
    subject_items = []
    for enr in enrollments:
        cls = enr.class_section
        course = cls.course
        # Course-specific assessment average
        course_scores = [a.obtained_score for a in assessments_db if a.class_id == cls.id]
        avg_s = float(sum(course_scores) / len(course_scores)) if course_scores else (feat.previous_semester_score if feat else 0.0)
        
        # Course-specific attendance
        course_att = [1 for a in attendance_db if a.class_id == cls.id and a.status.value == "PRESENT"]
        total_att = len([a for a in attendance_db if a.class_id == cls.id])
        att_rate = (len(course_att) / max(total_att, 1)) * 100.0 if total_att > 0 else (feat.attendance_percentage if feat else 0.0)
        
        c_risk = "HIGH" if avg_s < 50 or att_rate < 65 else ("MEDIUM" if avg_s < 65 or att_rate < 75 else "LOW")

        subject_items.append(SubjectPerformanceItem(
            course_code=course.code,
            course_name=course.name,
            credits=course.credits,
            average_score=round(avg_s, 1),
            attendance_rate=round(att_rate, 1),
            trend=feat.performance_trend if feat else 0.0,
            risk=c_risk
        ))

    return StudentDetail(
        id=student.id,
        roll_number=student.roll_number,
        first_name=student.first_name,
        last_name=student.last_name,
        full_name=f"{student.first_name} {student.last_name}",
        program_code=student.program.code,
        program_name=student.program.name,
        admission_year=student.admission_year,
        current_semester=student.current_semester,
        status=student.status.value,
        attendance_percentage=feat.attendance_percentage if feat else None,
        previous_semester_score=feat.previous_semester_score if feat else None,
        previous_gpa=feat.previous_gpa if feat else None,
        internal_assessment_score=feat.internal_assessment_score if feat else None,
        assignment_average=feat.assignment_average if feat else None,
        quiz_average=feat.quiz_average if feat else None,
        midterm_score=feat.midterm_score if feat else None,
        study_hours_per_week=feat.study_hours_per_week if feat else None,
        completed_assignments_ratio=feat.completed_assignments_ratio if feat else None,
        backlog_count=feat.backlog_count if feat else 0,
        performance_trend=feat.performance_trend if feat else 0.0,
        recent_decline=feat.recent_decline if feat else 0.0,
        predicted_score=pred.predicted_score if pred else None,
        predicted_score_lower=pred.predicted_score_lower if pred else None,
        predicted_score_upper=pred.predicted_score_upper if pred else None,
        predicted_grade=pred.predicted_grade if pred else None,
        risk_level=pred.final_risk_level.value if pred else "LOW",
        ml_risk_level=pred.ml_risk_level.value if pred else "LOW",
        rule_risk_level=pred.rule_risk_level.value if pred else "LOW",
        confidence_score=pred.confidence_score if pred else 0.85,
        assessments=assessment_items,
        recent_attendance=attendance_items,
        subjects=subject_items
    )
