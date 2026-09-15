import os
import numpy as np
import pandas as pd
from ml.features.schema import NUMERICAL_FEATURES, REGRESSION_TARGET, CLASSIFICATION_TARGET, FEATURE_BOUNDS

def generate_student_dataset(n_samples: int = 1500, random_seed: int = 42) -> pd.DataFrame:
    """
    Generate a realistic, synthetic academic dataset modeling institutional correlations,
    varied student profiles, and multi-factor academic risk.
    """
    np.random.seed(random_seed)

    # 1. Base student latent aptitude & historical baseline
    aptitude = np.random.normal(loc=72.0, scale=12.0, size=n_samples)
    aptitude = np.clip(aptitude, 35.0, 98.0)

    previous_semester_score = np.clip(aptitude + np.random.normal(0, 4.0, n_samples), 40.0, 98.0)
    previous_gpa = np.clip((previous_semester_score / 10.0) + np.random.normal(0, 0.3, n_samples), 3.5, 9.9)
    
    # 2. Study habits and attendance
    study_hours_per_week = np.clip((aptitude / 6.0) + np.random.normal(4.0, 3.5, n_samples), 1.0, 35.0)
    
    # Attendance: bimodal distribution (majority conscientious, subset chronic absenteeism)
    is_absentee = np.random.binomial(1, 0.18, n_samples)
    base_att = np.random.beta(a=8, b=2, size=n_samples) * 100.0 # centered around 80-90
    compromised_att = np.random.uniform(45.0, 72.0, size=n_samples)
    attendance_percentage = np.where(is_absentee == 1, compromised_att, base_att)
    attendance_percentage = np.clip(attendance_percentage, 40.0, 99.5)

    # 3. Continuous assessments
    att_factor = (attendance_percentage - 75.0) * 0.15
    study_factor = (study_hours_per_week - 12.0) * 0.4

    internal_assessment_score = np.clip(aptitude + att_factor + np.random.normal(0, 5.0, n_samples), 30.0, 98.0)
    assignment_average = np.clip(aptitude + (study_hours_per_week * 0.5) + np.random.normal(0, 4.5, n_samples), 35.0, 100.0)
    quiz_average = np.clip(aptitude + att_factor + np.random.normal(-2.0, 6.0, n_samples), 25.0, 98.0)
    midterm_score = np.clip(aptitude * 0.95 + study_factor + att_factor + np.random.normal(0, 6.5, n_samples), 20.0, 98.0)
    participation_score = np.clip((attendance_percentage * 0.8) + np.random.normal(10, 8.0, n_samples), 20.0, 98.0)

    # 4. Behavioral and course parameters
    completed_assignments_ratio = np.clip((assignment_average / 100.0) + np.random.normal(0.05, 0.08, n_samples), 0.3, 1.0)
    late_submission_ratio = np.clip((1.0 - completed_assignments_ratio) * 0.6 + np.random.exponential(0.05, n_samples), 0.0, 0.8)

    backlog_count = np.zeros(n_samples, dtype=int)
    for i in range(n_samples):
        if previous_semester_score[i] < 50.0:
            backlog_count[i] = np.random.choice([1, 2, 3], p=[0.5, 0.35, 0.15])
        elif previous_semester_score[i] < 60.0:
            backlog_count[i] = np.random.choice([0, 1, 2], p=[0.7, 0.25, 0.05])
        else:
            backlog_count[i] = np.random.choice([0, 1], p=[0.95, 0.05])

    subject_count = np.random.choice([4, 5, 6], size=n_samples, p=[0.15, 0.70, 0.15])

    # 5. Temporal dynamics (assessment slope & recent decline)
    # Simulate a subset (15%) experiencing mid-term academic decline
    is_declining = np.random.binomial(1, 0.16, n_samples)
    slope_noise = np.random.normal(0, 1.8, n_samples)
    performance_trend = np.where(is_declining == 1, np.random.uniform(-4.5, -1.2, n_samples), slope_noise)
    performance_trend = np.clip(performance_trend, -8.0, 8.0)

    recent_decline = np.where(is_declining == 1, performance_trend * 3.5 + np.random.normal(-3.0, 2.0, n_samples), performance_trend * 2.0 + np.random.normal(0, 2.5, n_samples))
    recent_decline = np.clip(recent_decline, -35.0, 25.0)

    recent_test_average = np.clip(midterm_score + recent_decline * 0.5 + np.random.normal(0, 3.0, n_samples), 20.0, 98.0)
    attendance_trend = np.clip(np.random.normal(0, 2.0, n_samples) + (performance_trend * 0.4), -10.0, 10.0)

    # 6. Synthesize realistic ground-truth final score
    # Final score is an authoritative aggregation of term performance plus exam performance
    final_score_raw = (
        0.28 * midterm_score +
        0.22 * internal_assessment_score +
        0.15 * assignment_average +
        0.12 * quiz_average +
        0.08 * recent_test_average +
        0.08 * previous_semester_score +
        0.04 * (study_hours_per_week * 1.5) +
        0.03 * participation_score
    )

    # Penalties for structural risk factors
    attendance_penalty = np.where(attendance_percentage < 75.0, (75.0 - attendance_percentage) * 0.25, 0.0)
    backlog_penalty = backlog_count * 2.2
    decline_penalty = np.where(recent_decline < -5.0, np.abs(recent_decline) * 0.18, 0.0)
    late_penalty = late_submission_ratio * 4.0

    final_score = final_score_raw - attendance_penalty - backlog_penalty - decline_penalty - late_penalty
    # Realistic measurement uncertainty / exam day variation
    final_score += np.random.normal(0.0, 3.2, n_samples)
    final_score = np.clip(final_score, 18.0, 98.5)
    final_score = np.round(final_score, 1)

    # 7. Ground-truth risk level classification
    risk_level = []
    for i in range(n_samples):
        score = final_score[i]
        att = attendance_percentage[i]
        dec = recent_decline[i]
        bkl = backlog_count[i]

        if score < 50.0 or (score < 58.0 and (att < 68.0 or dec < -10.0 or bkl >= 2)):
            risk_level.append("HIGH")
        elif score < 66.0 or (score < 72.0 and (att < 72.0 or dec < -6.0 or bkl >= 1)):
            risk_level.append("MEDIUM")
        else:
            risk_level.append("LOW")

    df = pd.DataFrame({
        "attendance_percentage": np.round(attendance_percentage, 1),
        "previous_semester_score": np.round(previous_semester_score, 1),
        "previous_gpa": np.round(previous_gpa, 2),
        "internal_assessment_score": np.round(internal_assessment_score, 1),
        "assignment_average": np.round(assignment_average, 1),
        "quiz_average": np.round(quiz_average, 1),
        "midterm_score": np.round(midterm_score, 1),
        "study_hours_per_week": np.round(study_hours_per_week, 1),
        "participation_score": np.round(participation_score, 1),
        "completed_assignments_ratio": np.round(completed_assignments_ratio, 2),
        "recent_test_average": np.round(recent_test_average, 1),
        "backlog_count": backlog_count,
        "subject_count": subject_count,
        "late_submission_ratio": np.round(late_submission_ratio, 2),
        "performance_trend": np.round(performance_trend, 2),
        "attendance_trend": np.round(attendance_trend, 2),
        "recent_decline": np.round(recent_decline, 2),
        REGRESSION_TARGET: final_score,
        CLASSIFICATION_TARGET: risk_level
    })

    return df

if __name__ == "__main__":
    os.makedirs("ml/data", exist_ok=True)
    df = generate_student_dataset(n_samples=1600, random_seed=42)
    output_path = "ml/data/training_data.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} samples saved to {output_path}")
    print("Risk distribution:")
    print(df[CLASSIFICATION_TARGET].value_counts(normalize=True))
    
    # Also save a sample 50-record CSV for test uploads
    sample_df = df.sample(n=50, random_state=123).copy()
    sample_path = "ml/data/sample_students.csv"
    sample_df.to_csv(sample_path, index=False)
    print(f"Sample data saved to {sample_path}")
