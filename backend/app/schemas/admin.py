from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class ModelVersionResponse(BaseModel):
    id: str
    version_tag: str
    model_type: str
    algorithm: str
    feature_schema_version: str
    status: str
    dataset_size: int
    metrics: Dict[str, Any]
    trained_at: datetime
    training_notes: Optional[str] = None
    is_active: bool

class ModelBundleResponse(BaseModel):
    id: str
    version_tag: str
    feature_schema_version: str
    training_dataset_version: str
    dataset_type: str
    status: str
    metrics: Dict[str, Any]
    calibration_metadata: Optional[Dict[str, Any]] = None
    trained_at: datetime
    activated_at: Optional[datetime] = None
    training_notes: Optional[str] = None
    is_active: bool

class DataQualityReport(BaseModel):
    total_students: int
    total_assessments: int
    total_attendance_records: int
    missing_features_count: int
    outlier_records_detected: int
    duplicate_roll_numbers: int
    data_freshness_timestamp: datetime
    quality_score_percentage: float

class AuditLogItem(BaseModel):
    id: str
    actor_username: Optional[str] = None
    action: str
    resource: str
    resource_id: Optional[str] = None
    ip_address: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    timestamp: datetime
    current_record_hash: Optional[str] = None

class InstitutionalMetricsResponse(BaseModel):
    total_students: int
    total_faculty: int
    total_courses: int
    average_predicted_score: Optional[float] = None
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    active_interventions_count: int
    completed_interventions_count: int
    average_intervention_score_gain: Optional[float] = None
    risk_distribution_percentage: Dict[str, float]
    department_summary: List[Dict[str, Any]]
