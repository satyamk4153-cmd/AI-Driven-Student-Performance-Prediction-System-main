import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple
from ml.features.schema import NUMERICAL_FEATURES, FEATURE_BOUNDS

def compute_linear_slope(values: List[float]) -> float:
    """Compute OLS linear regression slope over a temporal sequence of values."""
    if not values or len(values) < 2:
        return 0.0
    x = np.arange(len(values))
    y = np.array(values, dtype=float)
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    denominator = np.sum((x - x_mean) ** 2)
    if denominator == 0:
        return 0.0
    slope = np.sum((x - x_mean) * (y - y_mean)) / denominator
    return float(np.round(slope, 3))

def compute_recent_decline(historical_scores: List[float]) -> float:
    """
    Calculate the difference between recent performance (last 2 assessments) 
    and overall historical baseline. A negative value indicates recent decline.
    """
    if not historical_scores or len(historical_scores) < 3:
        return 0.0
    recent = np.mean(historical_scores[-2:])
    earlier = np.mean(historical_scores[:-2])
    return float(np.round(recent - earlier, 2))

def validate_and_clip_features(feature_dict: Dict[str, Any]) -> Dict[str, float]:
    """Validate that features are within realistic bounds and apply conservative clipping."""
    cleaned = {}
    for feat in NUMERICAL_FEATURES:
        val = feature_dict.get(feat, None)
        if val is None or pd.isna(val):
            # Impute domain-appropriate median default if missing
            val = 70.0 if "score" in feat or "average" in feat or "percentage" in feat else 0.0
        val = float(val)
        low, high = FEATURE_BOUNDS.get(feat, (-1000.0, 1000.0))
        clipped_val = max(low, min(high, val))
        cleaned[feat] = float(np.round(clipped_val, 3))
    return cleaned

def engineer_features_from_academic_records(
    attendance_records: List[Dict[str, Any]],
    assessment_records: List[Dict[str, Any]],
    previous_semester_score: float = 72.0,
    previous_gpa: float = 7.2,
    study_hours_per_week: float = 12.0,
    participation_score: float = 75.0,
    backlog_count: int = 0,
    subject_count: int = 5
) -> Dict[str, float]:
    """
    Synthesize raw academic events (attendance logs and assessment records)
    into the full engineered feature vector for model inference.
    """
    # 1. Attendance processing
    if attendance_records:
        present_count = sum(1 for a in attendance_records if a.get("status") in ["PRESENT", "EXCUSED"])
        attendance_percentage = (present_count / len(attendance_records)) * 100.0
        # Temporal attendance trend (binary present sequence slope)
        att_seq = [1.0 if a.get("status") in ["PRESENT", "EXCUSED"] else 0.0 for a in attendance_records]
        attendance_trend = compute_linear_slope(att_seq) * 10.0 # scale for visibility
    else:
        attendance_percentage = 75.0
        attendance_trend = 0.0

    # 2. Assessment processing
    quizzes = [a["obtained_score"] for a in assessment_records if a.get("assessment_type") == "QUIZ"]
    assignments = [a["obtained_score"] for a in assessment_records if a.get("assessment_type") == "ASSIGNMENT"]
    midterms = [a["obtained_score"] for a in assessment_records if a.get("assessment_type") == "MIDTERM"]
    internals = [a["obtained_score"] for a in assessment_records if a.get("assessment_type") == "INTERNAL"]
    all_scores = [a["obtained_score"] for a in sorted(assessment_records, key=lambda x: x.get("sequence_number", 1))]

    quiz_avg = float(np.mean(quizzes)) if quizzes else (previous_semester_score * 0.95)
    assignment_avg = float(np.mean(assignments)) if assignments else (previous_semester_score * 0.98)
    midterm_score = float(midterms[0]) if midterms else (previous_semester_score * 0.92)
    internal_avg = float(np.mean(internals)) if internals else (previous_semester_score * 0.94)

    total_assignments_assigned = max(len(assignments), 1)
    completed_assignments_count = sum(1 for a in assessment_records if a.get("assessment_type") == "ASSIGNMENT" and a.get("obtained_score", 0) > 0)
    completed_assignments_ratio = min(1.0, completed_assignments_count / total_assignments_assigned)

    late_count = sum(1 for a in assessment_records if a.get("is_late", False))
    late_submission_ratio = late_count / max(len(assessment_records), 1)

    recent_scores = all_scores[-3:] if len(all_scores) >= 3 else all_scores
    recent_test_average = float(np.mean(recent_scores)) if recent_scores else previous_semester_score
    performance_trend = compute_linear_slope(all_scores)
    recent_decline = compute_recent_decline(all_scores)

    raw_features = {
        "attendance_percentage": attendance_percentage,
        "previous_semester_score": previous_semester_score,
        "previous_gpa": previous_gpa,
        "internal_assessment_score": internal_avg,
        "assignment_average": assignment_avg,
        "quiz_average": quiz_avg,
        "midterm_score": midterm_score,
        "study_hours_per_week": study_hours_per_week,
        "participation_score": participation_score,
        "completed_assignments_ratio": completed_assignments_ratio,
        "recent_test_average": recent_test_average,
        "backlog_count": backlog_count,
        "subject_count": subject_count,
        "late_submission_ratio": late_submission_ratio,
        "performance_trend": performance_trend,
        "attendance_trend": attendance_trend,
        "recent_decline": recent_decline
    }

    return validate_and_clip_features(raw_features)
