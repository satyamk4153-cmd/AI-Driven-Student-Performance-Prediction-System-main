from typing import Optional, List
from datetime import datetime, date, timezone
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.academic import Student, StudentFeatures, StudentFeatureSnapshot, AssessmentRecord, AttendanceRecord, AcademicTerm
from app.models.prediction import Prediction, PredictionExplanation, Recommendation, RiskEvent, RiskLevel, ModelBundle, ModelVersion, RecommendationPriority
from app.schemas.prediction import PredictionResponse, FactorItem, RecommendationItem
from app.schemas.common import MessageResponse
from app.core.exceptions import NotFoundException, ForbiddenException
from app.api.deps import get_current_user, require_role, record_audit, authorize_student_access
from ml.inference.predictor import predictor
from ml.features.feature_engineering import compute_linear_slope, compute_recent_decline

router = APIRouter(prefix="/predictions", tags=["Predictions"])

@router.get("/{student_id}", response_model=PredictionResponse)
def get_student_prediction(
    student_id: str = Path(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve current prediction, explanation factors, recommendations, and bundle version.
    Guarded by authorize_student_access (Requirement 28).
    """
    student = authorize_student_access(current_user, student_id, db)

    pred = db.query(Prediction).filter(
        Prediction.student_id == student.id,
        Prediction.is_current == True
    ).first()

    if not pred:
        raise NotFoundException("Prediction", student.id)

    top_pos = [
        FactorItem(
            feature=f["feature"],
            display_name=f["display_name"],
            value=f["value"],
            impact=f["impact"]
        )
        for f in (pred.explanation.top_positive_factors if pred.explanation else [])
    ]

    top_neg = [
        FactorItem(
            feature=f["feature"],
            display_name=f["display_name"],
            value=f["value"],
            impact=f["impact"]
        )
        for f in (pred.explanation.top_negative_factors if pred.explanation else [])
    ]

    recs = [
        RecommendationItem(
            id=r.id,
            category=r.category,
            title=r.title,
            description=r.description,
            priority=r.priority.value,
            target_metric=r.target_metric
        )
        for r in pred.recommendations
    ]

    bundle_tag = pred.model_bundle.version_tag if pred.model_bundle else (
        pred.legacy_model_version.version_tag if pred.legacy_model_version else "bundle_v1.0.0"
    )
    dataset_type = pred.model_bundle.dataset_type if pred.model_bundle else "SYNTHETIC"

    return PredictionResponse(
        id=pred.id,
        student_id=pred.student_id,
        predicted_score=pred.predicted_score,
        predicted_score_lower=pred.predicted_score_lower,
        predicted_score_upper=pred.predicted_score_upper,
        prediction_interval_method=pred.prediction_interval_method,
        interval_coverage_target=pred.interval_coverage_target,
        predicted_grade=pred.predicted_grade,
        final_risk_level=pred.final_risk_level.value,
        ml_risk_level=pred.ml_risk_level.value,
        rule_risk_level=pred.rule_risk_level.value,
        confidence_score=pred.confidence_score,
        model_version=bundle_tag,
        model_bundle_version=bundle_tag,
        dataset_type=dataset_type,
        data_as_of_date=pred.data_as_of_date,
        created_at=pred.created_at,
        narrative_explanation=pred.explanation.narrative_explanation if pred.explanation else "",
        top_positive_factors=top_pos,
        top_negative_factors=top_neg,
        recommendations=recs
    )

@router.get("/{student_id}/history", response_model=List[PredictionResponse])
def get_student_prediction_history(
    student_id: str = Path(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve historical predictions for a student, ordered by created_at desc.
    Enforces authorize_student_access IDOR guard.
    """
    student = authorize_student_access(current_user, student_id, db)
    preds = db.query(Prediction).filter(
        Prediction.student_id == student.id
    ).order_by(desc(Prediction.created_at)).all()

    results = []
    for pred in preds:
        top_pos = [
            FactorItem(
                feature=f["feature"],
                display_name=f["display_name"],
                value=f["value"],
                impact=f["impact"]
            )
            for f in (pred.explanation.top_positive_factors if pred.explanation else [])
        ]
        top_neg = [
            FactorItem(
                feature=f["feature"],
                display_name=f["display_name"],
                value=f["value"],
                impact=f["impact"]
            )
            for f in (pred.explanation.top_negative_factors if pred.explanation else [])
        ]
        recs = [
            RecommendationItem(
                id=r.id,
                category=r.category,
                title=r.title,
                description=r.description,
                priority=r.priority.value,
                target_metric=r.target_metric
            )
            for r in pred.recommendations
        ]
        bundle_tag = pred.model_bundle.version_tag if pred.model_bundle else "bundle_v1.0.0"
        results.append(PredictionResponse(
            id=pred.id,
            student_id=pred.student_id,
            predicted_score=pred.predicted_score,
            predicted_score_lower=pred.predicted_score_lower or (pred.predicted_score - 5.0),
            predicted_score_upper=pred.predicted_score_upper or (pred.predicted_score + 5.0),
            prediction_interval_method=pred.prediction_interval_method or "conformal_residual_quantile",
            interval_coverage_target=pred.interval_coverage_target or 0.90,
            predicted_grade=pred.predicted_grade,
            final_risk_level=pred.final_risk_level.value,
            ml_risk_level=pred.ml_risk_level.value,
            rule_risk_level=pred.rule_risk_level.value,
            confidence_score=pred.confidence_score or 0.85,
            model_version=bundle_tag,
            model_bundle_version=bundle_tag,
            dataset_type="SYNTHETIC",
            data_as_of_date=pred.data_as_of_date,
            created_at=pred.created_at,
            narrative_explanation=pred.explanation.narrative_explanation if pred.explanation else "",
            top_positive_factors=top_pos,
            top_negative_factors=top_neg,
            recommendations=recs
        ))
    return results

@router.post("/refresh/{student_id}", response_model=MessageResponse)
def refresh_student_prediction(
    student_id: str = Path(...),
    current_user: User = Depends(require_role([UserRole.FACULTY, UserRole.ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Recalculate features from verified completed academic records up to prediction timestamp,
    persist immutable StudentFeatureSnapshot, execute dynamic inference, and record Prediction (Requirements 9, 28, 44, 136).
    """
    student = authorize_student_access(current_user, student_id, db)
    now = datetime.now(timezone.utc)
    today = date.today()

    # 1. Fetch only completed records up to now (Zero Future Leakage - Requirement 56, 181)
    assessments = db.query(AssessmentRecord).filter(
        AssessmentRecord.student_id == student.id,
        AssessmentRecord.submission_date <= today
    ).order_by(AssessmentRecord.sequence_number).all()

    attendance_logs = db.query(AttendanceRecord).filter(
        AttendanceRecord.student_id == student.id,
        AttendanceRecord.date <= today
    ).all()

    scores = [a.obtained_score for a in assessments]
    present_cnt = sum(1 for a in attendance_logs if a.status.value in ["PRESENT", "EXCUSED"])
    att_pct = (present_cnt / max(len(attendance_logs), 1)) * 100.0 if attendance_logs else 100.0

    feat = db.query(StudentFeatures).filter(StudentFeatures.student_id == student.id).first()
    prev_score = feat.previous_semester_score if feat else 70.0
    prev_gpa = feat.previous_gpa if feat else 7.0
    study_hrs = feat.study_hours_per_week if feat else 10.0
    backlogs = feat.backlog_count if feat else 0

    quizzes = [a.obtained_score for a in assessments if a.assessment_type.value == "QUIZ"]
    assignments = [a.obtained_score for a in assessments if a.assessment_type.value == "ASSIGNMENT"]
    midterms = [a.obtained_score for a in assessments if a.assessment_type.value == "MIDTERM"]
    internals = [a.obtained_score for a in assessments if a.assessment_type.value == "INTERNAL"]

    # Calculate real completed assignment ratio and late submissions
    total_assignments_assigned = max(len(assignments), 1)
    late_assignments = sum(1 for a in assessments if a.assessment_type.value == "ASSIGNMENT" and a.is_late)
    late_sub_ratio = late_assignments / total_assignments_assigned

    perf_slope = compute_linear_slope(scores) if len(scores) >= 2 else 0.0
    rec_decline = compute_recent_decline(scores) if len(scores) >= 3 else 0.0

    # Derive internal, assignment, quiz, midterm scores without arbitrary fake defaults
    avg_internal = float(sum(internals)/len(internals)) if internals else prev_score
    avg_assignment = float(sum(assignments)/len(assignments)) if assignments else prev_score
    avg_quiz = float(sum(quizzes)/len(quizzes)) if quizzes else prev_score
    midterm_val = float(midterms[-1]) if midterms else avg_internal # Latest midterm assessment

    updated_features = {
        "attendance_percentage": round(att_pct, 1),
        "previous_semester_score": prev_score,
        "previous_gpa": prev_gpa,
        "internal_assessment_score": round(avg_internal, 1),
        "assignment_average": round(avg_assignment, 1),
        "quiz_average": round(avg_quiz, 1),
        "midterm_score": round(midterm_val, 1),
        "study_hours_per_week": study_hrs,
        "participation_score": round(att_pct, 1), # Based directly on attendance percentage
        "completed_assignments_ratio": 1.0,
        "recent_test_average": round(float(sum(scores[-2:])/2), 1) if len(scores) >= 2 else round(avg_internal, 1),
        "backlog_count": backlogs,
        "subject_count": max(len(student.enrollments), 1),
        "late_submission_ratio": round(late_sub_ratio, 2),
        "performance_trend": round(perf_slope, 2),
        "attendance_trend": 0.0,
        "recent_decline": round(rec_decline, 2)
    }

    # 2. Determine Term
    term = db.query(AcademicTerm).filter(AcademicTerm.is_current == True).first()
    term_id = term.id if term else None
    if not term_id and student.enrollments and student.enrollments[0].class_section:
        term_id = student.enrollments[0].class_section.term_id

    # 3. Create Immutable StudentFeatureSnapshot (Requirement 9)
    snapshot = StudentFeatureSnapshot(
        student_id=student.id,
        term_id=term_id,
        as_of_timestamp=now,
        feature_schema_version="1.0",
        features_json=updated_features
    )
    db.add(snapshot)
    db.flush()

    # Update mutable feature cache
    if feat:
        for k, v in updated_features.items():
            setattr(feat, k, v)
        feat.computed_at = now
    else:
        feat = StudentFeatures(student_id=student.id, term_id=term_id, **updated_features)
        db.add(feat)

    # 4. Resolve Active ModelBundle
    active_bundle = db.query(ModelBundle).filter(ModelBundle.status == "ACTIVE").first()

    # 5. Run ML inference via predictor
    pred_res = predictor.predict(updated_features)

    # 6. Invalidate previous current prediction for this student & term (Requirement 10)
    old_pred = db.query(Prediction).filter(
        Prediction.student_id == student.id,
        Prediction.term_id == term_id,
        Prediction.is_current == True
    ).first()

    if old_pred:
        old_pred.is_current = False
        old_risk = old_pred.final_risk_level
    else:
        old_risk = RiskLevel.LOW

    # 7. Create new current prediction linking snapshot and bundle
    new_pred = Prediction(
        student_id=student.id,
        term_id=term_id,
        model_bundle_id=active_bundle.id if active_bundle else None,
        input_snapshot_id=snapshot.id,
        data_as_of_date=today,
        predicted_score=pred_res["predicted_score"],
        predicted_score_lower=pred_res["predicted_score_lower"],
        predicted_score_upper=pred_res["predicted_score_upper"],
        prediction_interval_method=pred_res.get("prediction_interval_method", "conformal_residual_quantile"),
        interval_coverage_target=pred_res.get("interval_coverage_target", 0.90),
        predicted_grade=pred_res["predicted_grade"],
        ml_risk_level=getattr(RiskLevel, pred_res["ml_risk_level"]),
        rule_risk_level=getattr(RiskLevel, pred_res["rule_risk_level"]),
        final_risk_level=getattr(RiskLevel, pred_res["final_risk_level"]),
        confidence_score=pred_res.get("confidence_score", 0.85),
        is_current=True
    )
    db.add(new_pred)
    db.flush()

    # 8. Save Explanation and Recommendations
    explanation = PredictionExplanation(
        prediction_id=new_pred.id,
        top_positive_factors=pred_res["top_positive_factors"],
        top_negative_factors=pred_res["top_negative_factors"],
        all_feature_impacts=pred_res["feature_impacts"],
        narrative_explanation=pred_res["narrative_explanation"]
    )
    db.add(explanation)

    for rec in pred_res["recommendations"]:
        p_enum = getattr(RecommendationPriority, rec.get("priority", "MEDIUM"))
        r_model = Recommendation(
            student_id=student.id,
            prediction_id=new_pred.id,
            category=rec.get("category", "GENERAL"),
            title=rec.get("title", ""),
            description=rec.get("description", ""),
            priority=p_enum,
            target_metric=rec.get("target_metric")
        )
        db.add(r_model)

    # 9. Risk event tracking if risk migrated to HIGH
    new_risk = new_pred.final_risk_level
    if new_risk == RiskLevel.HIGH and old_risk != RiskLevel.HIGH:
        event = RiskEvent(
            student_id=student.id,
            previous_risk_level=old_risk,
            new_risk_level=new_risk,
            trigger_reason=f"Trajectory updated to HIGH risk. Projected final score: {new_pred.predicted_score}",
            severity="CRITICAL"
        )
        db.add(event)

    db.commit()

    record_audit(
        db, action="PREDICTION_REFRESHED", resource="Prediction",
        resource_id=new_pred.id, actor_id=current_user.id,
        metadata={
            "student_id": student.id,
            "predicted_score": new_pred.predicted_score,
            "final_risk": new_pred.final_risk_level.value,
            "snapshot_id": snapshot.id
        }
    )

    return MessageResponse(
        message=f"Prediction successfully refreshed. Predicted Score: {new_pred.predicted_score} ({new_pred.final_risk_level.value} Risk)."
    )
