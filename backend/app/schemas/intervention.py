from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel

class InterventionOutcomeCreate(BaseModel):
    post_score: float
    post_attendance: float
    post_risk: str
    faculty_assessment: str
    outcome_notes: Optional[str] = None

class InterventionOutcomeResponse(BaseModel):
    id: str
    pre_score: float
    post_score: float
    pre_attendance: float
    post_attendance: float
    pre_risk: str
    post_risk: str
    score_improvement: float
    attendance_improvement: float
    faculty_assessment: str
    outcome_notes: Optional[str] = None
    recorded_at: datetime

class InterventionCreate(BaseModel):
    student_id: str
    intervention_type: str
    title: str
    description: str
    target_date: Optional[date] = None
    notes: Optional[str] = None

class InterventionUpdate(BaseModel):
    status: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    target_date: Optional[date] = None
    notes: Optional[str] = None

class InterventionResponse(BaseModel):
    id: str
    student_id: str
    student_name: str
    student_roll: str
    assigned_faculty_id: str
    assigned_faculty_name: str
    intervention_type: str
    title: str
    description: str
    status: str
    start_date: date
    target_date: date
    notes: Optional[str] = None
    created_at: datetime
    outcome: Optional[InterventionOutcomeResponse] = None
