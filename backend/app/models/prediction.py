import enum
from datetime import datetime, date, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, Date, DateTime, Enum, ForeignKey, Text, JSON, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class ModelType(str, enum.Enum):
    REGRESSION = "REGRESSION"
    CLASSIFICATION = "CLASSIFICATION"
    BUNDLE = "BUNDLE"

class ModelStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    VALIDATED = "VALIDATED"
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"

class RiskLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class RecommendationPriority(str, enum.Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class ModelBundle(BaseModel):
    """
    Unified, coherent Model Bundle abstraction (Requirement 11).
    Packages together regression model, classification model, explainability explainer,
    feature schema, preprocessing pipeline, test metrics, and calibration metadata.
    """
    __tablename__ = "model_bundles"

    version_tag = Column(String(50), unique=True, index=True, nullable=False) # e.g. "bundle_v1.0.0"
    feature_schema_version = Column(String(20), default="1.0", nullable=False)
    training_dataset_version = Column(String(50), nullable=False)
    preprocessing_version = Column(String(50), default="1.0", nullable=False)
    dataset_type = Column(String(20), default="SYNTHETIC", nullable=False) # "SYNTHETIC", "REAL", "MIXED"

    # Artifact file paths and integrity checksums (SHA-256)
    regression_model_artifact = Column(String(255), nullable=False)
    regression_artifact_checksum = Column(String(64), nullable=False)
    
    classification_model_artifact = Column(String(255), nullable=False)
    classification_artifact_checksum = Column(String(64), nullable=False)

    explainability_artifact = Column(String(255), nullable=True)
    explainability_artifact_checksum = Column(String(64), nullable=True)

    # Verification and performance metadata
    metrics_json = Column(JSON, nullable=False) # Test MAE, RMSE, R2, accuracy, high-risk recall, etc.
    calibration_metadata = Column(JSON, nullable=True) # Conformal interval coverage, Brier score, etc.
    status = Column(Enum(ModelStatus), default=ModelStatus.DRAFT, index=True, nullable=False)
    
    training_notes = Column(Text, nullable=True)
    trained_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    activated_at = Column(DateTime(timezone=True), nullable=True)
    activated_by = Column(String(36), nullable=True)

    predictions = relationship("Prediction", back_populates="model_bundle")

class ModelVersion(BaseModel):
    """Compatibility model for legacy single-model records."""
    __tablename__ = "model_versions"

    version_tag = Column(String(50), unique=True, index=True, nullable=False)
    model_type = Column(Enum(ModelType), nullable=False)
    algorithm = Column(String(100), nullable=False)
    feature_schema_version = Column(String(20), default="1.0", nullable=False)
    hyperparameters_json = Column(JSON, nullable=True)
    metrics_json = Column(JSON, nullable=False)
    status = Column(Enum(ModelStatus), default=ModelStatus.DRAFT, index=True, nullable=False)
    artifact_path = Column(String(255), nullable=False)
    dataset_size = Column(Integer, default=0, nullable=False)
    training_notes = Column(Text, nullable=True)
    trained_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    predictions = relationship("Prediction", back_populates="legacy_model_version")

class Prediction(BaseModel):
    """
    Historical and current academic predictions with immutable feature snapshots (Requirements 9, 10).
    """
    __tablename__ = "predictions"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    term_id = Column(String(36), ForeignKey("academic_terms.id"), index=True, nullable=False)
    model_bundle_id = Column(String(36), ForeignKey("model_bundles.id"), nullable=True, index=True)
    legacy_model_version_id = Column(String(36), ForeignKey("model_versions.id"), nullable=True)
    input_snapshot_id = Column(String(36), ForeignKey("student_feature_snapshots.id"), nullable=True, index=True)

    data_as_of_date = Column(Date, default=date.today, nullable=False)

    predicted_score = Column(Float, nullable=False) # Estimated score (0-100)
    predicted_score_lower = Column(Float, nullable=False) # Conformal lower bound
    predicted_score_upper = Column(Float, nullable=False) # Conformal upper bound
    prediction_interval_method = Column(String(50), default="conformal_residual_quantile", nullable=False)
    interval_coverage_target = Column(Float, default=0.90, nullable=False)
    predicted_grade = Column(String(5), nullable=False) # e.g. "B", "C"
    
    ml_risk_level = Column(Enum(RiskLevel), nullable=False)
    rule_risk_level = Column(Enum(RiskLevel), nullable=False)
    final_risk_level = Column(Enum(RiskLevel), index=True, nullable=False)
    
    confidence_score = Column(Float, default=0.85, nullable=False)
    is_current = Column(Boolean, default=True, index=True, nullable=False)

    student = relationship("Student", back_populates="predictions")
    term = relationship("AcademicTerm", back_populates="predictions")
    model_bundle = relationship("ModelBundle", back_populates="predictions")
    legacy_model_version = relationship("ModelVersion", back_populates="predictions")
    input_snapshot = relationship("StudentFeatureSnapshot", back_populates="predictions")
    explanation = relationship("PredictionExplanation", back_populates="prediction", uselist=False, cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="prediction", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_prediction_student_term_current", "student_id", "term_id", "is_current"),
        Index("idx_prediction_created", "created_at"),
    )

class PredictionExplanation(BaseModel):
    __tablename__ = "prediction_explanations"

    prediction_id = Column(String(36), ForeignKey("predictions.id"), unique=True, nullable=False)
    top_positive_factors = Column(JSON, nullable=False) # [{feature, value, impact, display_name}]
    top_negative_factors = Column(JSON, nullable=False) # [{feature, value, impact, display_name}]
    all_feature_impacts = Column(JSON, nullable=True)  # SHAP attribution vector
    narrative_explanation = Column(Text, nullable=False) # Deterministic academic text

    prediction = relationship("Prediction", back_populates="explanation")

class RiskEvent(BaseModel):
    __tablename__ = "risk_events"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    previous_risk_level = Column(Enum(RiskLevel), nullable=True)
    new_risk_level = Column(Enum(RiskLevel), nullable=False)
    trigger_reason = Column(String(255), nullable=False)
    severity = Column(String(20), default="WARNING", nullable=False) # INFO, WARNING, CRITICAL
    is_resolved = Column(Boolean, default=False, index=True, nullable=False)

    student = relationship("Student", back_populates="risk_events")

class Recommendation(BaseModel):
    __tablename__ = "recommendations"

    student_id = Column(String(36), ForeignKey("students.id"), index=True, nullable=False)
    prediction_id = Column(String(36), ForeignKey("predictions.id"), nullable=True)
    category = Column(String(50), nullable=False) # ATTENDANCE, ASSESSMENT, ASSIGNMENT, GENERAL
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(Enum(RecommendationPriority), default=RecommendationPriority.MEDIUM, nullable=False)
    target_metric = Column(String(100), nullable=True)
    is_dismissed = Column(Boolean, default=False, nullable=False)

    student = relationship("Student", back_populates="recommendations")
    prediction = relationship("Prediction", back_populates="recommendations")
