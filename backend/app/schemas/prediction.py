from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel

class FactorItem(BaseModel):
    feature: str
    display_name: str
    value: float
    impact: float

class RecommendationItem(BaseModel):
    id: Optional[str] = None
    category: str
    title: str
    description: str
    priority: str
    target_metric: Optional[str] = None

class PredictionResponse(BaseModel):
    id: str
    student_id: str
    predicted_score: float
    predicted_score_lower: float
    predicted_score_upper: float
    prediction_interval_method: Optional[str] = "conformal_residual_quantile"
    interval_coverage_target: Optional[float] = 0.90
    predicted_grade: str
    final_risk_level: str
    ml_risk_level: str
    rule_risk_level: str
    confidence_score: float
    model_version: Optional[str] = None
    model_bundle_version: Optional[str] = None
    dataset_type: Optional[str] = "SYNTHETIC"
    data_as_of_date: Optional[date] = None
    created_at: datetime
    narrative_explanation: str
    top_positive_factors: List[FactorItem]
    top_negative_factors: List[FactorItem]
    recommendations: List[RecommendationItem]

class WhatIfSimulateRequest(BaseModel):
    attendance_percentage: Optional[float] = None
    attendance_rate: Optional[float] = None
    study_hours_per_week: Optional[float] = None
    completed_assignments_ratio: Optional[float] = None
    quiz_average: Optional[float] = None
    internal_assessment_score: Optional[float] = None
    recent_test_average: Optional[float] = None
    previous_semester_score: Optional[float] = None

class WhatIfSimulateResponse(BaseModel):
    baseline_score: float
    projected_score: float
    score_difference: float
    baseline_risk: str
    projected_risk: str
    projected_grade: str
    projected_lower: float
    projected_upper: float
    disclaimer: str
    projected_top_positive: List[FactorItem]
    projected_top_negative: List[FactorItem]
    projected_recommendations: List[RecommendationItem]
