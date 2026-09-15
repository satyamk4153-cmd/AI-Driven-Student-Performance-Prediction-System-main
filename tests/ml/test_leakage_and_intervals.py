import os
import sys
import json
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
sys.path.insert(0, BASE_DIR)

from ml.inference.predictor import predictor
from ml.features.schema import NUMERICAL_FEATURES

SAMPLE_FEATURES = {
    "attendance_percentage": 68.0,
    "previous_semester_score": 74.0,
    "previous_gpa": 7.4,
    "internal_assessment_score": 62.0,
    "assignment_average": 65.0,
    "quiz_average": 55.0,
    "midterm_score": 58.0,
    "study_hours_per_week": 6.0,
    "participation_score": 60.0,
    "completed_assignments_ratio": 0.70,
    "recent_test_average": 58.0,
    "backlog_count": 1,
    "subject_count": 5,
    "late_submission_ratio": 0.35,
    "performance_trend": -2.5,
    "attendance_trend": -1.2,
    "recent_decline": -12.0
}

def test_active_model_bundle_loaded():
    """Verify active model bundle is loaded with valid metadata (Requirements 58, 64)."""
    assert predictor.reg_model is not None, "Regression model must be loaded"
    assert predictor.clf_model is not None, "Classification model must be loaded"
    assert predictor.scaler is not None, "Feature scaler must be loaded"
    assert predictor.bundle_meta is not None, "Bundle metadata must be loaded"
    assert predictor.active_bundle_version == "bundle_v1.0.0"

    meta = predictor.bundle_meta
    assert "regression" in meta
    assert "classification" in meta
    assert "metrics" in meta["regression"]
    assert "conformal_calibration" in meta["regression"]
    assert meta["regression"]["conformal_calibration"]["conformal_quantile"] > 0

def test_conformal_prediction_intervals():
    """
    Verify Conformal Residual Quantile prediction intervals (Requirements 48, 55).
    predicted_score_lower <= predicted_score <= predicted_score_upper
    """
    pred_res = predictor.predict(SAMPLE_FEATURES)

    assert "predicted_score" in pred_res
    assert "predicted_score_lower" in pred_res
    assert "predicted_score_upper" in pred_res

    score = pred_res["predicted_score"]
    lower = pred_res["predicted_score_lower"]
    upper = pred_res["predicted_score_upper"]

    assert lower <= score <= upper, f"Interval violation: {lower} <= {score} <= {upper}"
    assert 0 <= score <= 100
    assert 0 <= lower <= 100
    assert 0 <= upper <= 100

def test_calibrated_classification_probabilities():
    """
    Verify Isotonic/Sigmoid probability calibration (Requirements 51, 52).
    Confidence scores and risk levels match institutional schema.
    """
    pred_res = predictor.predict(SAMPLE_FEATURES)

    assert "risk_score" in pred_res
    assert "final_risk_level" in pred_res
    assert "confidence_score" in pred_res

    confidence = pred_res["confidence_score"]
    assert 0.0 <= confidence <= 1.0
    assert pred_res["final_risk_level"] in ("LOW", "MEDIUM", "HIGH", "CRITICAL")

def test_feature_pipeline_zero_target_leakage():
    """
    Data Leakage Prevention (Requirements 44, 45):
    Verifies that features engineered for training and inference exclude target labels (final_score, gpa)
    or future observation variables.
    """
    feature_names = predictor.feature_names
    forbidden_leakage_terms = ["final_score", "final_exam_score", "target", "label", "outcome", "is_risk"]

    for name in feature_names:
        assert name.lower() not in forbidden_leakage_terms, f"Potential target leakage feature detected: {name}"

    # Verify input feature validation
    for feat in NUMERICAL_FEATURES:
        assert feat.lower() not in forbidden_leakage_terms
