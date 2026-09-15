from typing import Dict, List, Any

def generate_deterministic_explanation(
    predicted_score: float,
    risk_level: str,
    top_positive: List[Dict[str, Any]],
    top_negative: List[Dict[str, Any]],
    feature_dict: Dict[str, float]
) -> str:
    """
    Generate an institutional, non-causal plain language explanation based on SHAP feature attributions.
    Never claims certainty or definitive causation.
    """
    sentences = []

    # Opening summary
    if risk_level == "HIGH":
        sentences.append(
            f"The statistical model estimates a projected final score of {predicted_score:.1f}, placing the student in the HIGH academic risk category."
        )
    elif risk_level == "MEDIUM":
        sentences.append(
            f"The model projects a final score of {predicted_score:.1f}, indicating MODERATE academic risk requiring supportive monitoring."
        )
    else:
        sentences.append(
            f"The model projects a satisfactory final score of {predicted_score:.1f}, consistent with LOW academic risk."
        )

    # Risk contributors
    if top_negative:
        neg_phrases = []
        for f in top_negative[:3]:
            feat = f["feature"]
            val = f["value"]
            if feat == "attendance_percentage":
                neg_phrases.append(f"an attendance rate of {val:.1f}% (below institutional benchmark)")
            elif feat == "recent_decline":
                neg_phrases.append(f"a recent assessment score decline of {abs(val):.1f} points")
            elif feat == "performance_trend":
                neg_phrases.append("a downward trajectory across continuous assessments")
            elif feat == "completed_assignments_ratio":
                neg_phrases.append(f"an assignment completion rate of {val*100:.0f}%")
            elif feat == "backlog_count":
                neg_phrases.append(f"{int(val)} active course backlog(s)")
            elif feat == "late_submission_ratio":
                neg_phrases.append(f"a high late submission frequency ({val*100:.0f}%)")
            else:
                neg_phrases.append(f"{f['display_name'].lower()} ({val:.1f})")

        joined_neg = ", ".join(neg_phrases)
        sentences.append(f"The primary factors downwardly influencing this statistical projection are {joined_neg}.")

    # Protective factors
    if top_positive:
        pos_phrases = []
        for f in top_positive[:2]:
            feat = f["feature"]
            val = f["value"]
            if feat == "previous_gpa":
                pos_phrases.append(f"strong cumulative GPA ({val:.2f})")
            elif feat == "study_hours_per_week":
                pos_phrases.append(f"consistent weekly self-study hours ({val:.1f} hrs/week)")
            elif feat == "attendance_percentage":
                pos_phrases.append(f"reliable attendance ({val:.1f}%)")
            elif feat == "assignment_average":
                pos_phrases.append(f"satisfactory assignment average ({val:.1f})")
            else:
                pos_phrases.append(f"positive {f['display_name'].lower()} ({val:.1f})")

        joined_pos = " and ".join(pos_phrases)
        sentences.append(f"Conversely, {joined_pos} provide stabilizing positive support.")

    sentences.append(
        "Please note: These model indicators represent statistical correlations observed in historical cohorts and should serve as advisory context alongside faculty judgment."
    )

    return " ".join(sentences)


def generate_actionable_recommendations(
    feature_dict: Dict[str, float],
    risk_level: str,
    top_negative: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generate evidence-based, actionable institutional recommendations grounded in student metrics.
    """
    recs = []
    att = feature_dict.get("attendance_percentage", 80.0)
    decline = feature_dict.get("recent_decline", 0.0)
    assignments_ratio = feature_dict.get("completed_assignments_ratio", 1.0)
    backlogs = feature_dict.get("backlog_count", 0)
    study_hours = feature_dict.get("study_hours_per_week", 10.0)

    # 1. Attendance Recommendation
    if att < 75.0:
        recs.append({
            "category": "ATTENDANCE",
            "title": "Attendance Recovery Protocol",
            "description": f"Current attendance ({att:.1f}%) is below the required 75% institutional threshold. Arrange a check-in with the academic advisor to identify schedule obstacles and establish a weekly attendance monitoring plan.",
            "priority": "HIGH" if att < 65.0 else "MEDIUM",
            "target_metric": "Attendance >= 75%"
        })

    # 2. Recent Assessment Decline
    if decline < -6.0:
        recs.append({
            "category": "ASSESSMENT",
            "title": "Targeted Subject Revision Sessions",
            "description": f"Continuous assessments reflect a recent drop of {abs(decline):.1f} points compared to earlier baseline scores. Recommend structured diagnostic review and faculty office-hour consultation on recent topics.",
            "priority": "HIGH" if decline < -12.0 else "MEDIUM",
            "target_metric": "Stabilize assessment trajectory"
        })

    # 3. Assignment Discipline
    if assignments_ratio < 0.75:
        recs.append({
            "category": "ASSIGNMENT",
            "title": "Assignment Completion Support",
            "description": f"Assignment submission completion is at {assignments_ratio*100:.0f}%. Implement an assignment timeline planner and connect the student with departmental peer tutoring support.",
            "priority": "HIGH" if assignments_ratio < 0.60 else "MEDIUM",
            "target_metric": "Assignment completion >= 85%"
        })

    # 4. Backlog Clearance Plan
    if backlogs > 0:
        recs.append({
            "category": "ACADEMIC_PLANNING",
            "title": "Backlog Clearance Academic Plan",
            "description": f"Student has {int(backlogs)} active course backlog(s). Structure a dedicated revision schedule that balances current semester workload with backlog exam preparation.",
            "priority": "HIGH" if backlogs >= 2 else "MEDIUM",
            "target_metric": "Zero outstanding backlogs"
        })

    # 5. Study Habit Adjustment
    if study_hours < 8.0:
        recs.append({
            "category": "STUDY_SKILLS",
            "title": "Structured Self-Study Time Allocation",
            "description": f"Reported weekly independent study ({study_hours:.1f} hrs) is below the recommended 12-15 hours per week for full-time course load. Introduce structured study blocks and active recall techniques.",
            "priority": "MEDIUM",
            "target_metric": "Study hours >= 12 hrs/week"
        })

    # General faculty mentorship if at high risk
    if risk_level == "HIGH" and len(recs) >= 2:
        recs.append({
            "category": "MENTORSHIP",
            "title": "Assigned Faculty Mentorship Meeting",
            "description": "Due to co-occurring academic and attendance risk signals, schedule an in-person advisory conference with the assigned faculty mentor to establish a holistic intervention agreement.",
            "priority": "HIGH",
            "target_metric": "Intervention agreement signed"
        })

    # Default reinforcement if low risk
    if not recs:
        recs.append({
            "category": "ENRICHMENT",
            "title": "Academic Momentum Reinforcement",
            "description": "Student is demonstrating steady progress across all key metrics. Encourage participation in research seminars, honors modules, or peer-mentoring leadership opportunities.",
            "priority": "LOW",
            "target_metric": "Maintain current trajectory"
        })

    return recs
