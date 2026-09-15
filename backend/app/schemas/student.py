from typing import Optional, List, Dict, Any
from datetime import date, datetime
from pydantic import BaseModel

class StudentSummary(BaseModel):
    id: str
    roll_number: str
    first_name: str
    last_name: str
    full_name: str
    program_code: str
    program_name: str
    current_semester: int
    status: str
    attendance_percentage: Optional[float] = None
    predicted_score: Optional[float] = None
    predicted_grade: Optional[str] = None
    risk_level: Optional[str] = None
    performance_trend: Optional[float] = None
    recent_decline: Optional[float] = None
    active_interventions_count: int = 0

class AssessmentItem(BaseModel):
    id: str
    title: str
    assessment_type: str
    sequence_number: int
    max_score: float
    obtained_score: float
    submission_date: date
    is_late: bool

class AttendanceDayItem(BaseModel):
    date: date
    status: str

class SubjectPerformanceItem(BaseModel):
    course_code: str
    course_name: str
    credits: int
    average_score: float
    attendance_rate: float
    trend: float
    risk: str

class StudentDetail(BaseModel):
    id: str
    user_id: Optional[str] = None
    roll_number: str
    first_name: str
    last_name: str
    full_name: str
    email: Optional[str] = None
    program_code: str
    program_name: str
    department_name: Optional[str] = None
    admission_year: int
    current_semester: int
    status: str
    
    # Feature snapshot
    attendance_percentage: Optional[float] = None
    previous_semester_score: Optional[float] = None
    previous_gpa: Optional[float] = None
    internal_assessment_score: Optional[float] = None
    assignment_average: Optional[float] = None
    quiz_average: Optional[float] = None
    midterm_score: Optional[float] = None
    study_hours_per_week: Optional[float] = None
    participation_score: Optional[float] = None
    completed_assignments_ratio: Optional[float] = None
    recent_test_average: Optional[float] = None
    backlog_count: Optional[int] = 0
    late_submission_ratio: Optional[float] = None
    performance_trend: Optional[float] = None
    recent_decline: Optional[float] = None
    
    # Current prediction details
    predicted_score: Optional[float] = None
    predicted_score_lower: Optional[float] = None
    predicted_score_upper: Optional[float] = None
    predicted_grade: Optional[str] = None
    final_risk_level: Optional[str] = None
    risk_level: Optional[str] = None
    ml_risk_level: Optional[str] = None
    rule_risk_level: Optional[str] = None
    confidence_score: Optional[float] = None
    prediction_date: Optional[datetime] = None
    
    # Explainability
    narrative_explanation: Optional[str] = None
    top_positive_factors: List[Dict[str, Any]] = []
    top_negative_factors: List[Dict[str, Any]] = []
    
    # Temporal histories
    assessment_history: List[AssessmentItem] = []
    attendance_history: List[AttendanceDayItem] = []
    subject_performances: List[SubjectPerformanceItem] = []
    assessments: List[AssessmentItem] = []
    recent_attendance: List[AttendanceDayItem] = []
    subjects: List[SubjectPerformanceItem] = []
