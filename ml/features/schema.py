"""Feature definitions, validation rules, and schema versioning for EduPredict ML models."""

FEATURE_SCHEMA_VERSION = "1.0"

# Numerical features used for model training and inference
NUMERICAL_FEATURES = [
    "attendance_percentage",
    "previous_semester_score",
    "previous_gpa",
    "internal_assessment_score",
    "assignment_average",
    "quiz_average",
    "midterm_score",
    "study_hours_per_week",
    "participation_score",
    "completed_assignments_ratio",
    "recent_test_average",
    "backlog_count",
    "subject_count",
    "late_submission_ratio",
    "performance_trend",
    "attendance_trend",
    "recent_decline"
]

FEATURE_DISPLAY_NAMES = {
    "attendance_percentage": "Attendance Rate (%)",
    "previous_semester_score": "Previous Semester Score",
    "previous_gpa": "Cumulative GPA",
    "internal_assessment_score": "Internal Assessment Score",
    "assignment_average": "Assignment Average",
    "quiz_average": "Quiz Average",
    "midterm_score": "Midterm Exam Score",
    "study_hours_per_week": "Weekly Self-Study Hours",
    "participation_score": "Class Participation Score",
    "completed_assignments_ratio": "Assignment Completion Ratio",
    "recent_test_average": "Recent Test Average",
    "backlog_count": "Active Course Backlogs",
    "subject_count": "Enrolled Course Count",
    "late_submission_ratio": "Late Submission Ratio",
    "performance_trend": "Performance Trajectory Slope",
    "attendance_trend": "Attendance Trend",
    "recent_decline": "Recent Assessment Margin (Decline)"
}

FEATURE_BOUNDS = {
    "attendance_percentage": (0.0, 100.0),
    "previous_semester_score": (0.0, 100.0),
    "previous_gpa": (0.0, 10.0),
    "internal_assessment_score": (0.0, 100.0),
    "assignment_average": (0.0, 100.0),
    "quiz_average": (0.0, 100.0),
    "midterm_score": (0.0, 100.0),
    "study_hours_per_week": (0.0, 80.0),
    "participation_score": (0.0, 100.0),
    "completed_assignments_ratio": (0.0, 1.0),
    "recent_test_average": (0.0, 100.0),
    "backlog_count": (0, 15),
    "subject_count": (1, 12),
    "late_submission_ratio": (0.0, 1.0),
    "performance_trend": (-50.0, 50.0),
    "attendance_trend": (-50.0, 50.0),
    "recent_decline": (-60.0, 60.0)
}

REGRESSION_TARGET = "final_score"
CLASSIFICATION_TARGET = "risk_level"

RISK_LEVEL_MAP = {
    0: "LOW",
    1: "MEDIUM",
    2: "HIGH"
}

RISK_LEVEL_REVERSE_MAP = {
    "LOW": 0,
    "MEDIUM": 1,
    "HIGH": 2
}
