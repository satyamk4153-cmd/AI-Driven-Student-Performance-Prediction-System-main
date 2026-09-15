import enum
from datetime import datetime, date, timezone
from sqlalchemy import Column, String, Float, Boolean, Date, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.prediction import RiskLevel

class InterventionType(str, enum.Enum):
    ACADEMIC_COUNSELLING = "ACADEMIC_COUNSELLING"
    MENTORING = "MENTORING"
    ADDITIONAL_PRACTICE = "ADDITIONAL_PRACTICE"
    ATTENDANCE_FOLLOWUP = "ATTENDANCE_FOLLOWUP"
    ASSIGNMENT_SUPPORT = "ASSIGNMENT_SUPPORT"
    SUBJECT_TUTORING = "SUBJECT_TUTORING"
    STUDY_PLANNING = "STUDY_PLANNING"

class InterventionStatus(str, enum.Enum):
    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

class Intervention(BaseModel):
    __tablename__ = "interventions"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    assigned_faculty_id = Column(String(36), ForeignKey("faculty.id"), index=True, nullable=False)
    intervention_type = Column(Enum(InterventionType), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(InterventionStatus), default=InterventionStatus.PLANNED, index=True, nullable=False)
    start_date = Column(Date, default=date.today, nullable=False)
    target_date = Column(Date, nullable=False)
    notes = Column(Text, nullable=True) # Faculty private notes

    # Immutable baseline snapshot at creation (Requirement 68)
    baseline_prediction_id = Column(String(36), nullable=True)
    baseline_predicted_score = Column(Float, nullable=True)
    baseline_risk_level = Column(Enum(RiskLevel), nullable=True)
    baseline_attendance = Column(Float, nullable=True)
    baseline_timestamp = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Student", back_populates="interventions")
    assigned_faculty = relationship("Faculty", back_populates="assigned_interventions")
    outcome = relationship("InterventionOutcome", back_populates="intervention", uselist=False, cascade="all, delete-orphan")

class InterventionOutcome(BaseModel):
    __tablename__ = "intervention_outcomes"

    intervention_id = Column(String(36), ForeignKey("interventions.id"), unique=True, nullable=False)
    pre_score = Column(Float, nullable=False)
    post_score = Column(Float, nullable=False)
    pre_attendance = Column(Float, nullable=False)
    post_attendance = Column(Float, nullable=False)
    pre_risk = Column(Enum(RiskLevel), nullable=False)
    post_risk = Column(Enum(RiskLevel), nullable=False)
    
    score_improvement = Column(Float, nullable=False) # post - pre
    attendance_improvement = Column(Float, nullable=False) # post - pre
    risk_reduced = Column(Boolean, default=False, nullable=False) # Boolean representation (Requirement 70)
    
    faculty_assessment = Column(Text, nullable=False)
    outcome_notes = Column(Text, nullable=True)
    recorded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    intervention = relationship("Intervention", back_populates="outcome")
