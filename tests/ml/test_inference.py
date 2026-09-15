import pytest
from ml.inference.predictor import predictor

def test_inference_pipeline():
    student_features = {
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

    res = predictor.predict(student_features)

    # Verify return schema
    assert "predicted_score" in res
    assert 0.0 <= res["predicted_score"] <= 100.0
    assert res["predicted_score_lower"] <= res["predicted_score"]
    assert res["predicted_score_upper"] >= res["predicted_score"]
    assert res["final_risk_level"] in ["LOW", "MEDIUM", "HIGH"]
    assert len(res["top_negative_factors"]) > 0
    assert len(res["narrative_explanation"]) > 20
    assert len(res["recommendations"]) > 0
