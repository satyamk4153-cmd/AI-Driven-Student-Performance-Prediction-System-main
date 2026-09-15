import pytest
from ml.features.feature_engineering import compute_linear_slope, compute_recent_decline, validate_and_clip_features
from ml.features.schema import NUMERICAL_FEATURES

def test_linear_slope_positive():
    scores = [60.0, 65.0, 70.0, 75.0, 80.0]
    slope = compute_linear_slope(scores)
    assert slope == 5.0

def test_linear_slope_negative():
    scores = [85.0, 80.0, 75.0, 70.0, 65.0]
    slope = compute_linear_slope(scores)
    assert slope == -5.0

def test_recent_decline_detection():
    scores = [75.0, 75.0, 75.0, 60.0, 55.0]
    decline = compute_recent_decline(scores)
    assert decline < -10.0 # Recent 2 avg is 57.5, earlier avg is 75.0 -> -17.5

def test_validate_and_clip_features():
    raw = {
        "attendance_percentage": 140.0, # exceeds 100
        "previous_semester_score": -20.0, # below 0
        "study_hours_per_week": 15.0
    }
    cleaned = validate_and_clip_features(raw)
    assert cleaned["attendance_percentage"] == 100.0
    assert cleaned["previous_semester_score"] == 0.0
    assert cleaned["study_hours_per_week"] == 15.0
    # Checks all numerical features exist in cleaned output
    for feat in NUMERICAL_FEATURES:
        assert feat in cleaned
